# CLAUDE.md — Kudbee server memory spine

Instructions for any agent (or human) working in this folder. Same convention as
kudbee-music's CLAUDE.md: when an instruction repeats or a mistake happens twice,
**save it here**.

## What this is

**Kudbee** — a self-hosted, multi-profile LLM server on this Lightning Studio
(RTX PRO 6000 Blackwell, ~97.9GB VRAM), serving the HERMES/kudbee-music
"bring-your-own-agent" tier (`docs/lightning-plan.md` in the reference clone).
One model resident at a time, hot-swapped per profile.

## The contract (never break these)

1. **`POST /predict`** with `{"prompt": "..."}` returns `{"output": "<text>"}` —
   this is what `studio/lightning.mjs` in kudbee-music depends on. The optional
   `"profile"` body field is additive; omitting it must always keep working.
2. **Bearer auth** on everything except `GET /health` (liveness, auth-exempt,
   no GPU work). Token lives ONLY in gitignored-style `.token_env` (chmod 600) —
   never in a tracked file, log, or commit.
3. **`~/kudbee-music-reference` is read-only.** Never edit, commit, or push there.

## Architecture (files & duties)

| File | Duty |
| --- | --- |
| `server.py` | LitServe server, port 8000. `/predict` (JSON) + `/predict_stream` (newline `{"chunk":...}`). Hot-swap `ModelManager` per worker; each of the 2 workers loads its own copy of the active model (~29GB each — accepted trade, the founder wants the VRAM used). |
| `kudbee.toml` | Live settings. `[profiles.*]` = named brains (lyrics/coding/stories/research: model + system + gen params), `active_profile`, `[server]` base URLs (single source of truth), `[ui]` phrases. Gen params + prompt are read PER REQUEST (no restart); changing a profile's `model` swaps on next request. |
| `kudbee_config.py` | The only code that reads/writes kudbee.toml. Atomic saves. |
| `kudbee.py` | Control Center TUI (curses, stdlib-only): status, VRAM meter, profile picker, live settings, streaming console with Kudbee thinking phrases. |
| `lyric-chat.py` | Simple streaming REPL CLI (`--once`, `--save`, `--public`). |
| `run-server.sh` | Supervisor: auto-restart on crash + port-free guard. Stop via `touch STOP`. |
| `restart.sh` | The sanctioned clean stop+start. Use after editing server.py/config. |
| `watchdog.sh` | Monitor: cheap `GET /health` per cycle, real inference every 10th; auto-heals ONLY by `./restart.sh`; alerts (watchdog-alerts.log) on OOM or >3 failed heals. Never edits code. |
| `keepalive.sh` | Optional: pings public URL for a fixed window to hold the Studio non-idle, then stops the server. |
| `.claude/agents/kudbee-watchdog.md` (project root) | Claude Code sub-agent for deep diagnosis when watchdog.sh escalates. |

## Hard-won rules

- **Model swap correctness:** old model must be freed before load (`del` +
  `empty_cache`); verified VRAM stays ~29GB/worker across swaps. If VRAM creeps,
  suspect a leaked reference in `ModelManager.ensure`.
- **Port 8000 lingers ~5s after kill** (LitServe workers). Anything that restarts
  must wait for the port (run-server.sh and restart.sh both do). Symptom if not:
  crash-loop on `[Errno 98] Address already in use`.
- **Health checks must not generate.** `GET /health` for liveness; full-inference
  pings are for deliberate verification only (they spin the GPU and can trigger a
  30s model swap if the active profile changed).
- **`$HOME` in Bash = `/teamspace/studios/this_studio`**, but some tools resolve
  `~` to `/home/zeus` (two mounts of the same volume — but path strings differ).
  Always use absolute `/teamspace/...` paths in scripts.
- **pkill self-match:** `pkill -f "hermes-lyric-server"` kills your own shell if
  its cwd/cmdline contains the string. Match on `hermes-lyric-server/server.py`.
- **No new runtime deps** without cause — TUI is stdlib curses on purpose (the
  HERMES $0 spirit). transformers/torch/litserve/accelerate are the stack.
- **Durability truth:** nothing on an interactive Studio survives the Studio's
  compute stopping. The real persistence path is a Lightning Deployment
  (`lightning_sdk.Deployment`) — Docker/MCP do not solve this (asked and answered
  3+ times; see memory).

## Ops quickstart

```bash
./restart.sh                  # clean reload after code/config change
./kudbee.py                   # Control Center TUI
./lyric-chat.py               # simple streaming REPL
nohup ./watchdog.sh & disown  # deploy the monitor
tail -f server.log            # model load / swap / errors
```

Client env (kudbee-music `.env.local`): `LIGHTNING_ENDPOINT=<public_base>/predict`,
`LIGHTNING_API_KEY=<token from .token_env>`.
