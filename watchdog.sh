#!/usr/bin/env bash
# Kudbee watchdog — safe monitor + auto-heal.
#
# Every INTERVAL seconds it checks the server's health and AUTO-FIXES only the
# known-safe failure: server down / not answering -> restart it (via the
# supervisor, which is the sanctioned restart path). Anything it can't safely
# fix (repeated restart failures, port stuck, out-of-memory) it logs LOUDLY to
# watchdog-alerts.log and leaves for a human — it never edits code or config.
#
#   ./watchdog.sh            run in the foreground
#   nohup ./watchdog.sh &    run detached
#
# Design mirrors the kudbee-music repo's rule: no unattended code changes; a
# monitor may restart a service but must not rewrite the thing it's watching.
set -u
DIR="/teamspace/studios/this_studio/hermes-lyric-server"
cd "$DIR" || exit 1
# shellcheck disable=SC1091
source "$DIR/.token_env"

INTERVAL="${WATCHDOG_INTERVAL:-30}"
BASE="http://localhost:8000"
ALERTS="$DIR/watchdog-alerts.log"
LOG="$DIR/watchdog.log"
MAX_CONSEC_RESTARTS=3      # if this many restarts in a row don't help -> alert & back off

log()   { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
alert() { echo "$(date -u +%FT%TZ) 🚨 $*" | tee -a "$ALERTS" >&2; }

# Cheap liveness: GET /health is auth-exempt and does NO GPU work. A full
# inference ping (which spins the GPU and can trigger a model swap) runs only
# every DEEP_EVERY cycles to confirm the model actually generates.
DEEP_EVERY=10

live() {
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/health" --max-time 5 2>/dev/null)
  [ "$code" = "200" ]
}

deep_healthy() {
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/predict" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $LYRIC_SERVER_TOKEN" \
    -d '{"prompt":"ping"}' --max-time 60 2>/dev/null)
  [ "$code" = "200" ]
}

healthy() {
  cycle=$((cycle + 1))
  if [ $((cycle % DEEP_EVERY)) -eq 0 ]; then deep_healthy; else live; fi
}

port_bound() { ss -ltn 2>/dev/null | grep -q ":8000 "; }

cycle=0
consec=0
log "watchdog started (interval ${INTERVAL}s, deep check every ${DEEP_EVERY} cycles)"
while true; do
  if healthy; then
    if [ "$consec" -ne 0 ]; then log "recovered — server healthy again"; fi
    consec=0
  else
    consec=$((consec + 1))
    # Distinguish "loading" from "dead": if port is bound but not 200, it may be
    # mid model-load — give it one grace cycle before acting.
    if port_bound && [ "$consec" -lt 2 ]; then
      log "not 200 but port bound — may be loading; grace cycle"
    elif [ "$consec" -gt "$MAX_CONSEC_RESTARTS" ]; then
      alert "server unhealthy after $((consec-1)) restarts — NOT healing further. Needs a human. Check: tail -50 $DIR/server.log"
      # Back off longer so we don't spam restarts/alerts.
      sleep $((INTERVAL * 4))
      continue
    else
      # check for OOM in the log — a restart won't fix that, so alert instead
      if tail -30 server.log 2>/dev/null | grep -qiE "out of memory|CUDA out of memory|OutOfMemoryError"; then
        alert "CUDA OUT OF MEMORY detected — a restart won't fix this. Reduce max_new_tokens or use a smaller profile model. Not auto-restarting."
        sleep $((INTERVAL * 4))
        continue
      fi
      log "server unhealthy (strike $consec) — AUTO-HEAL: restarting via ./restart.sh"
      ./restart.sh >> "$LOG" 2>&1
      # give the model time to load before the next check
      sleep 45
    fi
  fi
  sleep "$INTERVAL"
done
