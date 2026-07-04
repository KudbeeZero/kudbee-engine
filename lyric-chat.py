#!/usr/bin/env python3
"""Interactive terminal console for the Kudbee lyric server.

Type a lyric request, press Enter, get generated lyrics back — repeat.
Talks to the running LitServe server over HTTP (local port by default).

Usage:
    ./lyric-chat.py                 # interactive REPL against http://localhost:8000
    ./lyric-chat.py --url <URL>     # point at a different endpoint (e.g. the public one)
    ./lyric-chat.py --once "..."    # one-shot: generate for one prompt and exit
    ./lyric-chat.py --save          # append every result to lyrics-out.txt

The bearer token and default endpoint come from .token_env / the server's known
public URL; override the URL with --url. No secrets are printed.
"""
import argparse
import itertools
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import kudbee_config as _cfg  # noqa: E402  (single source of truth for URLs)
LOCAL_BASE = _cfg.base_url(public=False)
PUBLIC_BASE = _cfg.base_url(public=True)
SAVE_PATH = os.path.join(DIR, "lyrics-out.txt")

# Rotating "thinking" phrases, Claude-Code style but branded Kudbee.
KUDBEE_PHRASES = [
    "Kudbee Thinking",
    "Kudbee Coding",
    "Kudbee Vibing",
    "Kudbee Cooking",
    "Kudbee Riffing",
    "Kudbee Composing",
    "Kudbee Freestyling",
    "Kudbee Brainstorming",
    "Kudbee Dreaming",
    "Kudbee Wordsmithing",
]

# ANSI colors (fall back to no color if not a tty)
_TTY = sys.stdout.isatty()
def _c(code, s):
    return f"\033[{code}m{s}\033[0m" if _TTY else s
BOLD = lambda s: _c("1", s)
DIM = lambda s: _c("2", s)
CYAN = lambda s: _c("36", s)
GREEN = lambda s: _c("32", s)
RED = lambda s: _c("31", s)
YELLOW = lambda s: _c("33", s)


def load_token():
    """Read LYRIC_SERVER_TOKEN from the environment or .token_env."""
    tok = os.environ.get("LYRIC_SERVER_TOKEN")
    if tok:
        return tok
    env_path = os.path.join(DIR, ".token_env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                m = re.search(r'LYRIC_SERVER_TOKEN\s*=\s*"?([^"\n]+)"?', line)
                if m:
                    return m.group(1).strip()
    return None


class ThinkingSpinner:
    """Braille spinner + rotating 'Kudbee <verb>...' phrases, shown until the
    first token arrives. Cleared in-place so streamed text starts on a clean line.
    """
    def __init__(self):
        self._stop = threading.Event()
        self._thread = None
        self._maxlen = 0

    def __enter__(self):
        if _TTY:
            self._thread = threading.Thread(target=self._spin, daemon=True)
            self._thread.start()
        return self

    def _spin(self):
        frames = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        # Advance the phrase every ~1.2s, the spinner glyph every frame.
        phrase_iter = itertools.cycle(KUDBEE_PHRASES)
        phrase = next(phrase_iter)
        i = 0
        for ch in itertools.cycle(frames):
            if self._stop.is_set():
                break
            if i % 15 == 0 and i > 0:
                phrase = next(phrase_iter)
            line = f"{ch}  {phrase}..."
            self._maxlen = max(self._maxlen, len(line))
            sys.stdout.write("\r" + CYAN(line) + " " * (self._maxlen - len(line)))
            sys.stdout.flush()
            i += 1
            time.sleep(0.08)

    def __exit__(self, *a):
        self._stop.set()
        if self._thread:
            self._thread.join()
        if _TTY:
            sys.stdout.write("\r" + " " * (self._maxlen + 2) + "\r")
            sys.stdout.flush()


def _post(base, path, token, prompt, timeout=120):
    body = json.dumps({"prompt": prompt}).encode()
    return urllib.request.Request(
        base + path, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {token}"},
    )


def generate(base, token, prompt, timeout=120):
    """Non-streaming: POST /predict, return (text, elapsed). Used for health + --once."""
    req = _post(base, "/predict", token, prompt, timeout)
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode()
    elapsed = time.time() - t0
    data = json.loads(raw)
    text = (data.get("output") or data.get("text") or data.get("generated_text")
            or data.get("completion") or data.get("lyrics") or data.get("response") or "")
    if not text and isinstance(data.get("choices"), list) and data["choices"]:
        ch = data["choices"][0]
        text = ch.get("text") or (ch.get("message") or {}).get("content") or ""
    return text, elapsed


def generate_stream(base, token, prompt, on_first_token=None, timeout=120):
    """Streaming: POST /predict_stream, yield text chunks as they arrive.

    Calls on_first_token() exactly once, right before the first non-empty chunk,
    so the caller can clear the 'Kudbee Thinking...' spinner before printing.
    Returns nothing; iterate it. Raises on HTTP error.
    """
    req = _post(base, "/predict_stream", token, prompt, timeout)
    fired = False
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        for raw_line in resp:
            line = raw_line.decode().strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            chunk = obj.get("chunk", "")
            if not chunk:
                continue
            if not fired:
                fired = True
                if on_first_token:
                    on_first_token()
            yield chunk


def check_health(base, token):
    """Quick reachability probe against /predict. Returns (ok, detail)."""
    try:
        text, _ = generate(base, token, "ping", timeout=30)
        return True, text[:40]
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code} — {e.reason}"
    except Exception as e:
        return False, str(e)


def save_result(prompt, text):
    with open(SAVE_PATH, "a") as f:
        f.write(f"### {time.strftime('%Y-%m-%d %H:%M:%S')}  |  prompt: {prompt}\n")
        f.write(text.rstrip() + "\n\n")


def stream_to_terminal(base, token, prompt):
    """Show the Kudbee thinking spinner, then stream tokens live. Returns full text."""
    parts = []
    spinner = ThinkingSpinner()
    spinner.__enter__()
    stopped = False

    def _stop_spinner():
        nonlocal stopped
        if not stopped:
            spinner.__exit__()
            stopped = True
            print(BOLD(CYAN("Kudbee>")))

    t0 = time.time()
    try:
        for chunk in generate_stream(base, token, prompt, on_first_token=_stop_spinner):
            parts.append(chunk)
            sys.stdout.write(chunk)
            sys.stdout.flush()
    finally:
        if not stopped:
            spinner.__exit__()  # error before any token — clear the spinner
    elapsed = time.time() - t0
    text = "".join(parts)
    if text:
        print(DIM(f"\n\n[{elapsed:.1f}s]\n"))
    return text


def main():
    ap = argparse.ArgumentParser(description="Kudbee lyric terminal console")
    ap.add_argument("--public", action="store_true",
                    help="use the public HTTPS endpoint instead of localhost")
    ap.add_argument("--once", metavar="PROMPT",
                    help="generate once for PROMPT and exit (non-interactive)")
    ap.add_argument("--save", action="store_true",
                    help=f"append every result to {SAVE_PATH}")
    args = ap.parse_args()

    base = PUBLIC_BASE if args.public else LOCAL_BASE
    token = load_token()
    if not token:
        print(RED("ERROR: no bearer token found (set LYRIC_SERVER_TOKEN or check .token_env)"),
              file=sys.stderr)
        sys.exit(1)

    # One-shot mode (still streams to the terminal)
    if args.once:
        try:
            text = stream_to_terminal(base, token, args.once)
            if args.save and text:
                save_result(args.once, text)
        except Exception as e:
            print(RED(f"\ngeneration failed: {e}"), file=sys.stderr)
            sys.exit(1)
        return

    # Interactive REPL
    print(BOLD(CYAN("Kudbee lyric console")))
    print(DIM(f"endpoint: {base}"))
    print(DIM("checking server..."), end=" ", flush=True)
    ok, detail = check_health(base, token)
    if ok:
        print(GREEN("online ✓"))
    else:
        print(RED("unreachable ✗"))
        print(RED(f"  {detail}"))
        print(YELLOW("  Is the server running? Try: ./run-server.sh   (or check supervisor.log)"))
        sys.exit(1)
    print(DIM("Type a lyric request and press Enter. Ctrl-D or 'quit' to exit.\n"))

    while True:
        try:
            prompt = input(BOLD(GREEN("you> ")))
        except EOFError:
            print("\n" + DIM("bye."))
            break
        except KeyboardInterrupt:
            print("\n" + DIM("(Ctrl-C — type 'quit' or Ctrl-D to exit)"))
            continue

        prompt = prompt.strip()
        if not prompt:
            continue
        if prompt.lower() in ("quit", "exit", ":q"):
            print(DIM("bye."))
            break

        try:
            text = stream_to_terminal(base, token, prompt)
        except urllib.error.HTTPError as e:
            print(RED(f"  server error: HTTP {e.code} — {e.reason}\n"))
            continue
        except Exception as e:
            print(RED(f"  request failed: {e}\n"))
            continue

        if args.save and text:
            save_result(prompt, text)


if __name__ == "__main__":
    main()
