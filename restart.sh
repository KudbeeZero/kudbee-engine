#!/usr/bin/env bash
# Clean restart of the Kudbee server: stop supervisor + server (+ optional
# keepalive), wait for the port to free, then relaunch the supervisor.
# Safe to run after editing server.py / kudbee.toml to load new code.
set -u
DIR="/teamspace/studios/this_studio/hermes-lyric-server"
cd "$DIR" || exit 1

echo "[restart] stopping..."
[ -f keepalive.pid ]  && kill "$(cat keepalive.pid)"  2>/dev/null
touch STOP
[ -f supervisor.pid ] && kill "$(cat supervisor.pid)" 2>/dev/null
[ -f server.pid ]     && kill -9 "$(cat server.pid)"  2>/dev/null
sleep 3
pkill -9 -f "hermes-lyric-server/server.py" 2>/dev/null
pkill -9 -f "hermes-lyric-server/run-server.sh" 2>/dev/null

# wait up to 30s for port 8000 to be free
for _ in $(seq 1 30); do
  if ! ss -ltn 2>/dev/null | grep -q ":8000 "; then break; fi
  sleep 1
done
if ss -ltn 2>/dev/null | grep -q ":8000 "; then
  echo "[restart] WARNING: port 8000 still bound after 30s"
fi

rm -f STOP supervisor.pid server.pid
echo "[restart] launching supervisor..."
nohup ./run-server.sh >> supervisor.log 2>&1 &
disown
echo "[restart] supervisor pid $!  — model load takes ~30s. Watch: tail -f server.log"
