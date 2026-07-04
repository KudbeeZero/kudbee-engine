#!/usr/bin/env bash
# Keep the Studio active by pinging the lyric endpoint on a timer, for a fixed
# duration, then cleanly STOP the server (per the user's choice: stop the server
# at the 1-hour mark, leave the Studio itself running).
#
# Why this exists: Lightning auto-stops an *idle* interactive Studio. Periodic
# real traffic keeps it non-idle for the window. This does NOT and CANNOT keep
# the Studio alive if you explicitly stop it or if Lightning stops the compute
# for another reason — a process can't outlive its machine.
set -u

DIR="/teamspace/studios/this_studio/hermes-lyric-server"
cd "$DIR" || exit 1

# shellcheck disable=SC1091
source "$DIR/.token_env"

URL="$(python3 -c 'import sys; sys.path.insert(0, "'"$DIR"'"); import kudbee_config as c; print(c.base_url(public=True))')/predict"
DURATION_SECS=3600          # 1 hour
INTERVAL_SECS=240           # ping every 4 minutes
PROMPT='keepalive ping — write one short original line'

echo $$ > "$DIR/keepalive.pid"
START=$(date -u +%s)
END=$((START + DURATION_SECS))
echo "$(date -u +%FT%TZ) keepalive starting (pid $$), will run until $(date -u -d "@$END" +%FT%TZ)" \
  | tee -a "$DIR/keepalive.log"

while true; do
  NOW=$(date -u +%s)
  if [ "$NOW" -ge "$END" ]; then
    echo "$(date -u +%FT%TZ) 1-hour window elapsed — stopping server." | tee -a "$DIR/keepalive.log"
    break
  fi
  if [ -f "$DIR/STOP" ]; then
    echo "$(date -u +%FT%TZ) STOP file present — keepalive exiting early." | tee -a "$DIR/keepalive.log"
    break
  fi

  CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$URL" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $LYRIC_SERVER_TOKEN" \
    -d "{\"prompt\":\"$PROMPT\"}" \
    --max-time 60)
  REMAIN=$(( (END - NOW) / 60 ))
  echo "$(date -u +%FT%TZ) ping -> HTTP $CODE  (${REMAIN} min left)" | tee -a "$DIR/keepalive.log"

  sleep "$INTERVAL_SECS"
done

# --- Clean shutdown of the server (leave the Studio running) ---
echo "$(date -u +%FT%TZ) signalling supervisor to stop (touch STOP)" | tee -a "$DIR/keepalive.log"
touch "$DIR/STOP"

# Stop the supervisor loop, then the server process it manages.
if [ -f "$DIR/supervisor.pid" ]; then
  SUP_PID=$(cat "$DIR/supervisor.pid")
  kill "$SUP_PID" 2>/dev/null && echo "$(date -u +%FT%TZ) sent TERM to supervisor $SUP_PID" | tee -a "$DIR/keepalive.log"
fi
if [ -f "$DIR/server.pid" ]; then
  SRV_PID=$(cat "$DIR/server.pid")
  kill "$SRV_PID" 2>/dev/null && echo "$(date -u +%FT%TZ) sent TERM to server $SRV_PID" | tee -a "$DIR/keepalive.log"
fi

echo "$(date -u +%FT%TZ) done. Server stopped; Studio left running." | tee -a "$DIR/keepalive.log"
rm -f "$DIR/keepalive.pid"
