#!/usr/bin/env python3
"""
Kudbee Control Center — a full-screen terminal cockpit for the Kudbee model server.

  ./kudbee.py            launch the control center (against localhost:8000)
  ./kudbee.py --public   drive the public HTTPS endpoint instead

Panels:
  • Header   — brand, live server status, active profile, resident model
  • Sidebar  — profile picker (switch the active model brain) + VRAM meter
  • Console  — type a request, watch it stream token-by-token with Kudbee phrases
  • Settings — nudge the active profile's temperature / max tokens live
  • Footer   — keybindings

Pure stdlib (curses) — no extra deps, in the $0 spirit of the HERMES brain.
"""
import argparse
import curses
import json
import os
import queue
import subprocess
import threading
import time
import urllib.error
import urllib.request

import kudbee_config as cfg

DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_BASE = cfg.base_url(public=False)
PUBLIC_BASE = cfg.base_url(public=True)


def load_token():
    tok = os.environ.get("LYRIC_SERVER_TOKEN")
    if tok:
        return tok
    p = os.path.join(DIR, ".token_env")
    if os.path.exists(p):
        with open(p) as f:
            for line in f:
                if "LYRIC_SERVER_TOKEN" in line and "=" in line:
                    return line.split("=", 1)[1].strip().strip('"')
    return None


# ------------------------------------------------------------------ HTTP layer
def _req(base, path, token, payload):
    return urllib.request.Request(
        base + path, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {token}"},
    )


def health(base, token=None):
    """Cheap liveness probe: GET /health (auth-exempt, no GPU work)."""
    try:
        with urllib.request.urlopen(base + "/health", timeout=5) as r:
            return r.status == 200
    except Exception:
        return False


def stream_generate(base, token, prompt, profile, out_q, stop_evt):
    """Stream chunks into out_q as ('chunk', text); end with ('done', secs) or
    ('error', msg). Runs in a background thread."""
    t0 = time.time()
    try:
        r = _req(base, "/predict_stream", token,
                 {"prompt": prompt, "profile": profile})
        with urllib.request.urlopen(r, timeout=300) as resp:
            for raw in resp:
                if stop_evt.is_set():
                    break
                line = raw.decode().strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ch = obj.get("chunk", "")
                if ch:
                    out_q.put(("chunk", ch))
        out_q.put(("done", time.time() - t0))
    except urllib.error.HTTPError as e:
        out_q.put(("error", f"HTTP {e.code} {e.reason}"))
    except Exception as e:
        out_q.put(("error", str(e)))


# --------------------------------------------------------------- system probes
def gpu_mem():
    """Return (used_mib, total_mib) or (None, None)."""
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, timeout=5,
        ).decode().strip().splitlines()[0]
        u, t = (int(x) for x in out.split(","))
        return u, t
    except Exception:
        return None, None


def server_pids():
    try:
        out = subprocess.check_output(
            ["pgrep", "-f", "hermes-lyric-server/server.py"],
            stderr=subprocess.DEVNULL, timeout=5,
        ).decode().split()
        return [int(p) for p in out]
    except Exception:
        return []


# --------------------------------------------------------------------- the app
class ControlCenter:
    def __init__(self, base, token):
        self.base = base
        self.token = token
        self.status = "checking"          # checking | online | offline
        self.gpu = (None, None)
        self.pids = []
        self.transcript = []              # list of (role, text)
        self.input_buf = ""
        self.streaming = False
        self.gen_q = queue.Queue()
        self.stop_evt = threading.Event()
        self.thinking_i = 0
        self.msg = ""                     # transient status line
        self.msg_until = 0
        self.mode = "console"             # console | settings
        self.settings_row = 0
        self.scroll = 0                   # console scrollback offset (lines)
        self._bg_stop = threading.Event()

    # --- background pollers -------------------------------------------------
    def _poll_loop(self):
        while not self._bg_stop.is_set():
            self.gpu = gpu_mem()
            self.pids = server_pids()
            self.status = "online" if (self.pids and health(self.base, self.token)) else "offline"
            for _ in range(20):  # ~2s between full polls, responsive to stop
                if self._bg_stop.is_set():
                    return
                time.sleep(0.1)

    def flash(self, text, secs=2.5):
        self.msg = text
        self.msg_until = time.time() + secs

    # --- actions ------------------------------------------------------------
    def switch_profile(self, name):
        try:
            cfg.set_active_profile(name)
            self.flash(f"active profile → {name}  (loads on next request)")
        except Exception as e:
            self.flash(f"switch failed: {e}")

    def adjust_setting(self, delta):
        prof = cfg.active_profile_name()
        fields = ["temperature", "max_new_tokens", "top_p"]
        field = fields[self.settings_row % len(fields)]
        cur = cfg.get_profile(prof)[field]
        if field == "max_new_tokens":
            new = max(16, int(cur) + int(delta * 32))
        else:
            new = round(min(2.0, max(0.0, float(cur) + delta * 0.05)), 2)
        cfg.set_profile_value(prof, field, new)
        self.flash(f"{prof}.{field} = {new}")

    def submit(self, prompt):
        if self.streaming or not prompt.strip():
            return
        prof = cfg.active_profile_name()
        self.transcript.append(("you", prompt))
        self.transcript.append((f"kudbee:{prof}", ""))  # placeholder to append into
        self.scroll = 0
        self.streaming = True
        self.stop_evt.clear()
        threading.Thread(
            target=stream_generate,
            args=(self.base, self.token, prompt, prof, self.gen_q, self.stop_evt),
            daemon=True,
        ).start()

    def pump_stream(self):
        drained = False
        try:
            while True:
                kind, val = self.gen_q.get_nowait()
                drained = True
                if kind == "chunk":
                    role, txt = self.transcript[-1]
                    self.transcript[-1] = (role, txt + val)
                elif kind == "done":
                    self.streaming = False
                    self.flash(f"done [{val:.1f}s]")
                elif kind == "error":
                    self.streaming = False
                    role, txt = self.transcript[-1]
                    self.transcript[-1] = (role, txt + f"  ⟨error: {val}⟩")
        except queue.Empty:
            pass
        return drained


# ------------------------------------------------------------------ rendering
THINK = ["Kudbee Thinking"]  # replaced from config at startup


def draw(stdscr, app):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    C = curses.color_pair
    accent = C(1)
    dim = C(2)
    ok = C(3)
    bad = C(4)
    you = C(5)

    # ---- header ----
    title = " ▚▞ KUDBEE CONTROL CENTER ▞▚ "
    stdscr.addstr(0, 0, title.ljust(w)[:w], accent | curses.A_BOLD | curses.A_REVERSE)
    prof = cfg.active_profile_name()
    plabel = cfg.get_profile(prof).get("label", prof)
    model = cfg.model_id(prof).split("/")[-1]
    st = app.status
    st_attr = ok if st == "online" else (bad if st == "offline" else dim)
    line = f" server: "
    stdscr.addstr(1, 0, line, dim)
    stdscr.addstr(1, len(line), f"{st:<8}", st_attr | curses.A_BOLD)
    stdscr.addstr(1, len(line) + 9, f" profile: ", dim)
    stdscr.addstr(1, len(line) + 19, f"{plabel} ", accent | curses.A_BOLD)
    stdscr.addstr(1, len(line) + 19 + len(plabel) + 1, f" model: {model}", dim)

    # ---- vram meter ----
    used, total = app.gpu
    if used is not None:
        frac = used / total
        barw = max(10, w - 30)
        fill = int(frac * barw)
        bar = "█" * fill + "░" * (barw - fill)
        mattr = ok if frac < 0.75 else (C(6) if frac < 0.9 else bad)
        stdscr.addstr(2, 1, "VRAM ", dim)
        stdscr.addstr(2, 6, bar[:barw], mattr)
        stdscr.addstr(2, 6 + barw + 1, f"{used//1024}/{total//1024}GB", dim)
    else:
        stdscr.addstr(2, 1, "VRAM  (nvidia-smi unavailable)", dim)

    # ---- sidebar: profiles ----
    side_w = 22
    top = 4
    stdscr.addstr(top, 1, "PROFILES", accent | curses.A_BOLD)
    for i, name in enumerate(cfg.profile_names()):
        lbl = cfg.get_profile(name).get("label", name)
        marker = "●" if name == prof else "○"
        attr = accent | curses.A_BOLD if name == prof else dim
        stdscr.addstr(top + 1 + i, 1, f" {i+1} {marker} {lbl}"[:side_w], attr)

    # settings hint in sidebar
    sy = top + 2 + len(cfg.profile_names())
    stdscr.addstr(sy, 1, "SETTINGS", accent | curses.A_BOLD)
    p = cfg.get_profile(prof)
    fields = [("temp", p["temperature"]), ("max_tok", p["max_new_tokens"]),
              ("top_p", p["top_p"])]
    for i, (k, v) in enumerate(fields):
        sel = app.mode == "settings" and i == app.settings_row % 3
        attr = (accent | curses.A_REVERSE) if sel else dim
        stdscr.addstr(sy + 1 + i, 1, f" {k:<7} {v}"[:side_w], attr)

    # ---- console (right of sidebar) ----
    cx = side_w + 2
    cw = w - cx - 1
    stdscr.addstr(top, cx, "CONSOLE", accent | curses.A_BOLD)
    # render transcript bottom-up
    body_top = top + 1
    body_bot = h - 4
    lines = []
    for role, text in app.transcript:
        if role == "you":
            prefix, rattr = "you> ", you
        else:
            tag = role.split(":", 1)[1] if ":" in role else ""
            prefix, rattr = (f"kudbee[{tag}]> " if tag else "kudbee> "), accent
        for j, seg in enumerate(_wrap(prefix + text, cw)):
            lines.append((seg, rattr if j == 0 else 0))
        lines.append(("", 0))  # breathing room between turns
    # thinking indicator while streaming
    if app.streaming:
        phrase = THINK[app.thinking_i % len(THINK)]
        spin = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"[app.thinking_i % 10]
        lines.append((f"{spin}  {phrase}...", C(6)))
    pane = body_bot - body_top
    app.scroll = max(0, min(app.scroll, max(0, len(lines) - pane)))
    end = len(lines) - app.scroll
    visible = lines[max(0, end - pane):end]
    if app.scroll:
        stdscr.addstr(top, cx + 9, f" ↑{app.scroll} more below ", C(6))
    for i, (seg, attr) in enumerate(visible):
        try:
            stdscr.addstr(body_top + i, cx, seg[:cw], attr)
        except curses.error:
            pass

    # ---- input line ----
    iy = h - 3
    stdscr.addstr(iy, 0, "─" * w, dim)
    prompt_lbl = "  ✎ "
    stdscr.addstr(iy + 1, 0, prompt_lbl, accent | curses.A_BOLD)
    buf = app.input_buf[-(w - len(prompt_lbl) - 1):]
    stdscr.addstr(iy + 1, len(prompt_lbl), buf, curses.A_BOLD)

    # ---- footer ----
    if app.msg and time.time() < app.msg_until:
        foot = f"  {app.msg}"
        fattr = accent
    else:
        foot = ("  [1-4] profile   [Tab] settings   [↑↓/+-] adjust   [Enter] send   "
                "[PgUp/PgDn] scroll   [Esc] stop   [Ctrl-C] quit")
        fattr = dim
    stdscr.addstr(h - 1, 0, foot.ljust(w)[:w], fattr)

    # cursor at input
    try:
        stdscr.move(iy + 1, min(len(prompt_lbl) + len(buf), w - 1))
    except curses.error:
        pass
    stdscr.refresh()


def _wrap(text, width):
    """Word-aware wrap that preserves blank lines."""
    out = []
    for para in text.split("\n"):
        if para == "":
            out.append("")
            continue
        line = ""
        for word in para.split(" "):
            # hard-break pathological words longer than the pane
            while len(word) > width:
                out.append(word[:width])
                word = word[width:]
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= width:
                line += " " + word
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


# ---------------------------------------------------------------- main loop
def run(stdscr, base, token):
    global THINK
    THINK = cfg.load()["ui"].get("thinking_phrases", ["Kudbee Thinking"])

    curses.curs_set(1)
    curses.use_default_colors()
    stdscr.nodelay(True)
    stdscr.timeout(80)
    # color pairs: 1 accent, 2 dim, 3 ok(green), 4 bad(red), 5 you(magenta), 6 warn(yellow)
    accent_map = {"cyan": curses.COLOR_CYAN, "magenta": curses.COLOR_MAGENTA,
                  "green": curses.COLOR_GREEN, "blue": curses.COLOR_BLUE,
                  "yellow": curses.COLOR_YELLOW}
    acc = accent_map.get(cfg.load()["ui"].get("accent", "cyan"), curses.COLOR_CYAN)
    curses.init_pair(1, acc, -1)
    curses.init_pair(2, 8, -1)
    curses.init_pair(3, curses.COLOR_GREEN, -1)
    curses.init_pair(4, curses.COLOR_RED, -1)
    curses.init_pair(5, curses.COLOR_MAGENTA, -1)
    curses.init_pair(6, curses.COLOR_YELLOW, -1)

    app = ControlCenter(base, token)
    poller = threading.Thread(target=app._poll_loop, daemon=True)
    poller.start()

    last_spin = 0
    try:
        while True:
            if app.pump_stream():
                pass
            # advance spinner
            if app.streaming and time.time() - last_spin > 0.1:
                app.thinking_i += 1
                last_spin = time.time()

            draw(stdscr, app)

            try:
                ch = stdscr.getch()
            except curses.error:
                ch = -1
            if ch == -1:
                continue

            if ch in (3,):  # Ctrl-C
                break
            elif ch == 27:  # Esc — stop streaming
                if app.streaming:
                    app.stop_evt.set()
                    app.flash("stopped")
                else:
                    app.mode = "console"
            elif ch == 9:  # Tab — toggle settings focus
                app.mode = "settings" if app.mode == "console" else "console"
            elif ch == curses.KEY_PPAGE:  # PgUp — scroll back
                app.scroll += 5
            elif ch == curses.KEY_NPAGE:  # PgDn — scroll forward
                app.scroll = max(0, app.scroll - 5)
            elif app.mode == "settings" and ch in (curses.KEY_UP, curses.KEY_DOWN):
                app.settings_row += (-1 if ch == curses.KEY_UP else 1)
            elif app.mode == "settings" and ch in (ord("+"), ord("="), curses.KEY_RIGHT):
                app.adjust_setting(+1)
            elif app.mode == "settings" and ch in (ord("-"), ord("_"), curses.KEY_LEFT):
                app.adjust_setting(-1)
            elif ch in (ord("1"), ord("2"), ord("3"), ord("4")):
                names = cfg.profile_names()
                idx = ch - ord("1")
                if idx < len(names) and not app.input_buf:
                    app.switch_profile(names[idx])
                else:
                    app.input_buf += chr(ch)
            elif ch in (curses.KEY_ENTER, 10, 13):
                prompt = app.input_buf.strip()
                app.input_buf = ""
                if prompt:
                    app.submit(prompt)
            elif ch in (curses.KEY_BACKSPACE, 127, 8):
                app.input_buf = app.input_buf[:-1]
            elif 32 <= ch < 127:
                app.input_buf += chr(ch)
    finally:
        app._bg_stop.set()
        app.stop_evt.set()


def main():
    ap = argparse.ArgumentParser(description="Kudbee Control Center")
    ap.add_argument("--public", action="store_true", help="use the public HTTPS endpoint")
    args = ap.parse_args()
    base = PUBLIC_BASE if args.public else LOCAL_BASE
    token = load_token()
    if not token:
        raise SystemExit("no LYRIC_SERVER_TOKEN (check .token_env)")
    curses.wrapper(run, base, token)


if __name__ == "__main__":
    main()
