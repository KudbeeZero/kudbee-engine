#!/usr/bin/env bash
# Supervisor for the HERMES lyric server.
# - Loads the bearer token from .token_env
# - Runs server.py, and AUTO-RESTARTS it if it exits/crashes
# - Detaches from the terminal (survives SSH/browser disconnect) when launched
#   with nohup ... & (see start.sh). It CANNOT survive the Studio's compute
#   being stopped by Lightning — nothing can; the machine going away kills every
#   process on it.
#
# Stop it cleanly with:  touch <DIR>/STOP   (checked between restarts)
# or:                    kill $(cat <DIR>/supervisor.pid)
set -u

DIR="/teamspace/studios/this_studio/hermes-lyric-server"
cd "$DIR" || exit 1

# shellcheck disable=SC1091
source "$DIR/.token_env"

if [ -z "${LYRIC_SERVER_TOKEN:-}" ]; then
  echo "$(date -u +%FT%TZ) FATAL: LYRIC_SERVER_TOKEN not set (check .token_env)" >&2
  exit 1
fi

echo $$ > "$DIR/supervisor.pid"
rm -f "$DIR/STOP"

echo "$(date -u +%FT%TZ) supervisor starting (pid $$)"

wait_for_port_free() {
  # LitServe workers can hold port 8000 for a few seconds after the main
  # process dies. Kill any stragglers and wait until the port is actually free
  # so the next launch doesn't crash-loop on [Errno 98] Address already in use.
  for _ in $(seq 1 30); do
    if ! ss -ltn 2>/dev/null | grep -q ":8000 "; then
      return 0
    fi
    pkill -9 -f "hermes-lyric-server/server.py" 2>/dev/null
    sleep 1
  done
  echo "$(date -u +%FT%TZ) WARNING: port 8000 still bound after 30s; launching anyway." >&2
}

while true; do
  if [ -f "$DIR/STOP" ]; then
    echo "$(date -u +%FT%TZ) STOP file present — supervisor exiting, not restarting."
    break
  fi

  wait_for_port_free
  echo "$(date -u +%FT%TZ) launching server.py"
  python3 "$DIR/server.py" >> "$DIR/server.log" 2>&1 &
  SERVER_PID=$!
  echo "$SERVER_PID" > "$DIR/server.pid"
  echo "$(date -u +%FT%TZ) server.py running (pid $SERVER_PID)"

  # Wait for the server process to exit for any reason.
  wait "$SERVER_PID"
  EXIT_CODE=$?
  echo "$(date -u +%FT%TZ) server.py exited (code $EXIT_CODE)"

  # If we were asked to stop, don't restart.
  if [ -f "$DIR/STOP" ]; then
    echo "$(date -u +%FT%TZ) STOP file present after exit — not restarting."
    break
  fi

  echo "$(date -u +%FT%TZ) restarting in 5s..."
  sleep 5
done

echo "$(date -u +%FT%TZ) supervisor stopped."
rm -f "$DIR/supervisor.pid"
