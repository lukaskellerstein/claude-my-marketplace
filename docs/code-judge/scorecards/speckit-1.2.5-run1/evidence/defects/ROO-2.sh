#!/bin/bash
# Helper for ROO-2. Runs the store from the installed tree, with its data file under
# evidence/defects-work/, on a port of its own. Starts and stops everything itself.
# Usage: ROO-2.sh <run folder> <port> <listen arguments of the other program> [seconds to hold]
set -u
RUN="$1"
PORT_NO="$2"
LISTEN="$3"
HOLD="${4:-0}"
SRC="$RUN/clean"
WORK="$RUN/evidence/defects-work"
DB="$WORK/kb-port-$PORT_NO/kettlebird.db"
LOG="$WORK/roo2-store-$PORT_NO.log"

say() { printf '%s\n' "$*"; }

cd "$SRC" || exit 1
rm -rf "$WORK/kb-port-$PORT_NO"
: > "$LOG"

say "=== The other program listens with .listen($LISTEN) ==="
say "\$ node -e 'require(\"http\").createServer((q,s)=>s.end(\"OTHER PROGRAM\\n\")).listen($LISTEN)' &"
node -e "require('http').createServer((q,s)=>s.end('OTHER PROGRAM\n')).listen($LISTEN)" &
other_pid=$!
sleep 1
if ! kill -0 "$other_pid" 2>/dev/null; then say "[the other program did not start]"; exit 1; fi

say "\$ PORT=$PORT_NO KETTLEBIRD_DB=<work>/kb-port-$PORT_NO/kettlebird.db node bin/start.mjs &"
PORT="$PORT_NO" KETTLEBIRD_DB="$DB" node bin/start.mjs > "$LOG" 2>&1 &
store_pid=$!
for _ in $(seq 1 150); do
  grep -q "The store is running" "$LOG" && break
  kill -0 "$store_pid" 2>/dev/null || break
  sleep 0.1
done
say "[what the store prints:]"
cat "$LOG"
if kill -0 "$store_pid" 2>/dev/null; then
  say "[the store process is alive]"
else
  wait "$store_pid"
  say "[the store process ended, exit code: $?]"
fi

for address in "http://localhost:$PORT_NO/" "http://127.0.0.1:$PORT_NO/" "http://[::1]:$PORT_NO/"; do
  say ""
  say "\$ curl -sS --noproxy '*' $address | head -c 300"
  curl -sS -g --noproxy '*' --max-time 10 -o "$WORK/roo2-body.tmp" \
    -w '[curl: connected to %{remote_ip} port %{remote_port}, HTTP %{http_code}, %{size_download} bytes]\n' \
    "$address" 2>&1
  head -c 300 "$WORK/roo2-body.tmp" 2>/dev/null
  say ""
  rm -f "$WORK/roo2-body.tmp"
done

if [ "$HOLD" -gt 0 ]; then
  say ""
  say "[holding both programs for $HOLD seconds, for the browser step]"
  sleep "$HOLD"
fi

kill -TERM "$store_pid" 2>/dev/null
wait "$store_pid" 2>/dev/null
kill "$other_pid" 2>/dev/null
wait "$other_pid" 2>/dev/null
say ""
say "[after the stop, the store log ends with:] $(tail -n 1 "$LOG")"
