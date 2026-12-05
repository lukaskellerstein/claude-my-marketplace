#!/bin/bash
# Helper for ROO-1. Works only on copies of the tree, under evidence/defects-work/.
# Usage: ROO-1.sh <run folder> <part: a|b|c>
set -u
RUN="$1"
PART="$2"
SRC="$RUN/clean"
WORK="$RUN/evidence/defects-work"

say() { printf '%s\n' "$*"; }

fresh_copy() { # $1 = target folder: the store, with no node_modules and no data file
  rm -rf "$1"
  mkdir -p "$1"
  rsync -a --exclude node_modules --exclude data --exclude test-results "$SRC/" "$1/"
}

launch() { # $1 = port (only used when the store gets as far as its settings)
  say "\$ ./\"Start Kettlebird.command\" < /dev/null"
  PORT="$1" timeout 90 ./"Start Kettlebird.command" < /dev/null 2>&1
  say "[exit code: $?]"
}

wait_for_node_modules() {
  for _ in $(seq 1 6000); do
    [ -d node_modules ] && return 0
    sleep 0.01
  done
  return 1
}

case "$PART" in
a)
  say "=== Part A: the steps of the finding ==="
  fresh_copy "$WORK/roo1-a"
  cd "$WORK/roo1-a" || exit 1
  say "\$ ls -d node_modules"
  ls -d node_modules 2>&1
  say "\$ mkdir node_modules"
  mkdir node_modules
  say ""
  say "--- start 1 ---"
  launch 4611
  say ""
  say "--- start 2 ---"
  launch 4611
  say ""
  say "\$ ls -la node_modules"
  ls -la node_modules
  ;;
b)
  say "=== Part B: a real 'npm ci --omit=dev', cut off with kill -9, then the launcher ==="
  fresh_copy "$WORK/roo1-b"
  cd "$WORK/roo1-b" || exit 1
  export npm_config_cache="$WORK/npm-cache-b" # an empty cache, as on the first start of the owners
  rm -rf "$npm_config_cache"
  say "\$ npm ci --omit=dev &   # empty npm cache; then: kill -9 as soon as node_modules is there"
  npm ci --omit=dev > "$WORK/roo1-b-npm.log" 2>&1 &
  npm_pid=$!
  if wait_for_node_modules; then
    pkill -9 -P "$npm_pid" 2>/dev/null
    kill -9 "$npm_pid" 2>/dev/null
    say "\$ kill -9 $npm_pid"
  else
    say "[node_modules never came]"
  fi
  wait "$npm_pid" 2>/dev/null
  say "[npm exit code: $?]"
  say "[npm output:]"
  cat "$WORK/roo1-b-npm.log"
  say "\$ find node_modules -maxdepth 2 | head -40"
  find node_modules -maxdepth 2 2>&1 | head -40
  say "\$ find node_modules -type f | wc -l"
  find node_modules -type f 2>/dev/null | wc -l
  say ""
  say "--- start 1 ---"
  launch 4614
  say ""
  say "--- start 2 ---"
  launch 4614
  ;;
c)
  say "=== Part C: a second window, while the first-time install of the first window still runs ==="
  fresh_copy "$WORK/roo1-c"
  cd "$WORK/roo1-c" || exit 1
  export npm_config_cache="$WORK/npm-cache-c"
  rm -rf "$npm_config_cache"
  say "\$ PORT=4612 ./\"Start Kettlebird.command\" < /dev/null > first.log 2>&1 &   # window 1, no node_modules yet"
  PORT=4612 ./"Start Kettlebird.command" < /dev/null > "$WORK/roo1-c-first.log" 2>&1 &
  first=$!
  if ! wait_for_node_modules; then say "[node_modules never came]"; fi
  say "--- window 2, started as soon as node_modules is there ---"
  launch 4613
  # Give window 1 time to end its install and start the store, then stop it.
  for _ in $(seq 1 900); do
    grep -q "The store is running" "$WORK/roo1-c-first.log" && break
    kill -0 "$first" 2>/dev/null || break
    sleep 0.1
  done
  kill -TERM "$first" 2>/dev/null
  wait "$first" 2>/dev/null
  say ""
  say "--- window 1, its whole output (stopped by this helper with SIGTERM at the end) ---"
  cat "$WORK/roo1-c-first.log"
  say "[exit code of window 1: $?]"
  ;;
esac
