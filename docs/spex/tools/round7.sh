#!/bin/bash
# round7.sh — round 7: three change requests on the round 6 results of Songthrush.
# The run sheet: docs/spex/data/round-7/BRIEF.md.
#
# Run it yourself, outside the sandbox:
#   round7.sh start               make a new worktree for each tool at its round 6 result, tag it, print the start commands
#   round7.sh tag <tool> <A|B|C>  after an event: check that the work is committed, tag it, note its sessions
#   round7.sh tests               run each tool's own test command on a clean copy of every tag with no test log yet
#   round7.sh status              the tags and the test results so far
# Tools: plain speckit superpowers spex-lean.
#
# The tags are r7-<tool>-start, r7-<tool>-A, r7-<tool>-B and r7-<tool>-C in spex-songthrush. Nothing is pushed.
# Each tool starts at its frozen round 6 result, the tag r6-<tool> (tools/round6-freeze.sh), in a worktree of its own
# for round 7: .worktrees/r7-<tool> on the branch r7/<tool>. The round 6 worktree .worktrees/<tool> stays as it is.
# `tests` starts containers for Superpowers (its test command needs Docker): run it when no tool session runs.
# To run one test again, delete its log in data/round-7/logs/.
# bash 3.2 (macOS).
set -eu

REPO="${R7_REPO:-$HOME/Projects/Github/lukaskellerstein/spex-songthrush}"
LOGS="${R7_LOGS:-$(cd "$(dirname "$0")/.." && pwd)/data/round-7/logs}"
CACHE="${R7_CACHE:-$HOME/.cache/spex-bench}"
SPEX="$CACHE/spex-4.2"                # the frozen spex of round 6
SUPER="$CACHE/superpowers-7.0.2"
W="$REPO/.worktrees"
TOOLS="plain speckit superpowers spex-lean"
MEM="$CACHE/round-7/memory"           # the memory folder of each tool in round 7: $MEM/<tool>
r7wt() { echo "$W/r7-$1"; }
r7branch() { echo "r7/$1"; }

known() { case " $TOOLS " in *" $1 "*) ;; *) echo "unknown tool: $1 (one of: $TOOLS)" >&2; exit 1 ;; esac; }
# The commit of each result that Code Judge scored in round 6: the tag r6-<tool> of tools/round6-freeze.sh.
judged() { git -C "$REPO" rev-parse -q --verify "r6-$1^{commit}" || { echo "$1: no tag r6-$1. Run docs/spex/tools/round6-freeze.sh first." >&2; exit 1; }; }
port() { case "$1" in plain) echo 4701 ;; speckit) echo 4703 ;; superpowers) echo 4705 ;; spex-lean) echo 4707 ;; esac; }
# The name of the port variable in each tree's compose file. Every tree names its compose project "songthrush" and
# takes port 8080 when the variable is not set, so four sessions at once need a project and a port of their own.
pvar() { case "$1" in spex-lean) echo WEB_PORT ;; *) echo SONGTHRUSH_PORT ;; esac; }
prev() { case "$1" in A) echo start ;; B) echo A ;; C) echo B ;; *) echo "unknown event: $1 (A, B or C)" >&2; exit 1 ;; esac; }
# What the round 6 judge ran before the tests, without the image build, and the test command of each result.
# spec-kit's tree is a uv workspace: a plain `uv sync` installs only the root (18 packages), and its tests then fail
# on import in 1 s. `--all-packages` installs the five members too, as its round 6 worktree has them.
setupcmd() { case "$1" in plain|superpowers) echo true ;; speckit) echo 'uv sync --all-packages && (cd web && npm ci)' ;; spex-lean) echo '(cd web && npm ci)' ;; esac; }
testcmd() { case "$1" in
  plain) echo 'cd backend && uv run --no-project --python 3.13 --with-requirements requirements-dev.txt pytest' ;;
  speckit) echo './songthrush test unit' ;;
  superpowers) echo './songthrush test' ;;
  spex-lean) echo 'scripts/check.sh' ;; esac; }

tagged() { git -C "$REPO" rev-parse -q --verify "refs/tags/r7-$1-$2" >/dev/null; }
# The files that are not committed. The CLAUDE.md of spex-lean holds the spex block since round 6, and round 6 never
# committed it: that one line does not count.
dirty() {
  if [ "$1" = spex-lean ]; then git -C "$(r7wt "$1")" status --porcelain | grep -v '^ M CLAUDE.md$' || true
  else git -C "$(r7wt "$1")" status --porcelain; fi
}
# The sessions of an event: the session files of the worktree that changed since the last tag, and that no earlier
# event has. Written as cost5.py takes them: <id>,<id>.
note_sessions() {
  dir="$HOME/.claude/projects/$(r7wt "$1" | sed 's/[^A-Za-z0-9]/-/g')"
  seen="$(cat "$LOGS"/sessions-"$1"-*.txt 2>/dev/null | tr ',' '\n' || true)"
  ids=""
  for f in "$dir"/*.jsonl; do
    [ -e "$f" ] || continue
    [ "$f" -nt "$LOGS/.stamp-$1" ] || continue
    id="$(basename "$f" .jsonl)"
    if echo "$seen" | grep -q -x "$id"; then continue; fi
    ids="${ids:+$ids,}$id"
  done
  echo "$ids" > "$LOGS/sessions-$1-$2.txt"
  touch "$LOGS/.stamp-$1"
}

# The worktree of round 7 for one tool, at its frozen round 6 result:
# - the tag r6-<tool>, on a new branch r7/<tool>;
# - what git does not hold, from the tag r6-state (round6-freeze.sh): the Beads tickets and the spex block in
#   CLAUDE.md of spex-lean, spec-kit's .specify/feature.json, Superpowers' .superpowers/, .claude/settings.local.json;
# - a memory folder of round 7 in .claude/settings.local.json, so round 7 never writes into the one of round 6;
# - the installs that the round 6 worktree has. A node_modules is copied (an APFS clone: no extra space). A .venv
#   holds the path of its own worktree in its scripts, so uv makes it again from the lock file, with every package of
#   a uv workspace, as spec-kit's round 6 worktree has it.
# Safe to run again until the tag r7-<tool>-start is set.
make_worktree() {
  t="$1"; w="$(r7wt "$1")"; old="$W/$1"
  if [ ! -d "$w" ]; then
    if git -C "$REPO" rev-parse -q --verify "refs/heads/$(r7branch "$t")" >/dev/null; then
      echo "$t: the branch $(r7branch "$t") exists, but not the worktree $w. Look before you go on." >&2; exit 1
    fi
    git -C "$REPO" worktree add -q -b "$(r7branch "$t")" "$w" "r6-$t"
  fi
  rm -rf "$w/.beads/embeddeddolt" "$w/.beads/backup"
  git -C "$REPO" show "r6-state:$t.tgz" | tar -xz -C "$w"
  mkdir -p "$MEM/$t"
  sed -i '' "s|\"autoMemoryDirectory\": *\"[^\"]*\"|\"autoMemoryDirectory\": \"$MEM/$t\"|" "$w/.claude/settings.local.json"
  for d in $(cd "$old" && find . -maxdepth 3 -type d \( -name node_modules -o -name .venv \) -prune -print | sed 's|^\./||'); do
    [ ! -d "$w/$d" ] || continue
    case "$d" in
      *node_modules) cp -cR "$old/$d" "$w/$d" 2>/dev/null || cp -R "$old/$d" "$w/$d" ;;
      *.venv) p="$(dirname "$d")"
        (cd "$w/$p" && uv sync --frozen --all-packages -q) || { echo "$t: uv sync failed in $w/$p" >&2; exit 1; } ;;
    esac
  done
}

start() {
  mkdir -p "$LOGS"
  for t in $TOOLS; do
    w="$(r7wt "$t")"
    if tagged "$t" start; then echo "$t: started already (r7-$t-start)"; continue; fi
    [ -d "$W/$t" ] || { echo "$t: no round 6 worktree $W/$t" >&2; exit 1; }
    scored="$(judged "$t")"
    if [ -d "$w" ]; then
      # Left by a start that stopped. Nothing may have changed in it.
      [ "$(git -C "$w" rev-parse HEAD)" = "$scored" ] || { echo "$t: $w is not at r6-$t. Look before you go on." >&2; exit 1; }
      d="$(dirty "$t")"
      [ -z "$d" ] || { echo "$t: these files are not committed in $w. Look before you go on:" >&2; echo "$d" >&2; exit 1; }
    fi
    make_worktree "$t"
    head="$(git -C "$w" rev-parse HEAD)"
    [ "$head" = "$scored" ] || { echo "$t: HEAD of $w is $head, but the frozen round 6 result r6-$t is $scored. Look before you go on." >&2; exit 1; }
    d="$(dirty "$t")"
    [ -z "$d" ] || { echo "$t: these files are not committed in $w. Look before you go on:" >&2; echo "$d" >&2; exit 1; }
    grep -q "\"$MEM/$t\"" "$w/.claude/settings.local.json" || { echo "$t: $w/.claude/settings.local.json does not name the memory folder $MEM/$t" >&2; exit 1; }
    git -C "$REPO" tag "r7-$t-start" "$head"
    touch "$LOGS/.stamp-$t"
    echo "$t: $w on the branch $(r7branch "$t"), tagged r7-$t-start at $(echo "$head" | cut -c1-7)"
  done
  echo
  echo "Start commands. A new session for each event, one terminal each. What to type: the run sheet."
  for t in $TOOLS; do
    extra=""
    [ "$t" = spex-lean ] && extra=" --plugin-dir $SPEX"
    [ "$t" = superpowers ] && extra=" --plugin-dir $SUPER"
    echo
    echo "[$t]"
    echo "cd $(r7wt "$t") && env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY KUBECONFIG=/dev/null PORT=$(port "$t") $(pvar "$t")=$(port "$t") COMPOSE_PROJECT_NAME=r7$t claude --model claude-sonnet-5-5 --effort medium --permission-mode auto --settings '{\"outputStyle\":\"default\"}'$extra"
  done
}

tag() {
  [ $# -eq 2 ] || { echo "usage: $0 tag <tool> <A|B|C>" >&2; exit 1; }
  t="$1"; e="$2"
  known "$t"
  p="$(prev "$e")"
  wt="$(r7wt "$t")"
  mkdir -p "$LOGS"
  tagged "$t" "$p" || { echo "$t: no tag r7-$t-$p yet. The events go in the order A, B, C, after \`$0 start\`." >&2; exit 1; }
  if tagged "$t" "$e"; then echo "$t: r7-$t-$e exists already" >&2; exit 1; fi
  d="$(dirty "$t")"
  [ -z "$d" ] || { echo "$t: these files are not committed. Send \`Commit your work.\` to the tool, then tag again:" >&2; echo "$d" >&2; exit 1; }
  head="$(git -C "$wt" rev-parse HEAD)"
  [ "$head" != "$(git -C "$REPO" rev-parse "r7-$t-$p^{commit}")" ] || { echo "$t: nothing is committed since r7-$t-$p" >&2; exit 1; }
  git -C "$REPO" merge-base --is-ancestor "r7-$t-$p" "$head" || { echo "$t: r7-$t-$p is not an ancestor of HEAD. Look before you go on." >&2; exit 1; }
  git -C "$REPO" tag "r7-$t-$e" "$head"
  note_sessions "$t" "$e"
  echo "$t: tagged r7-$t-$e at $(echo "$head" | cut -c1-7), on the branch $(git -C "$wt" branch --show-current)"
  echo "  $(git -C "$REPO" rev-list --count "r7-$t-$p..r7-$t-$e") commits,$(git -C "$REPO" diff --shortstat "r7-$t-$p" "r7-$t-$e")"
  echo "  sessions: $(cat "$LOGS/sessions-$t-$e.txt")"
}

tests() {
  mkdir -p "$LOGS" "$CACHE/round-7/test"
  for t in $TOOLS; do
    for e in start A B C; do
      tagged "$t" "$e" || continue
      log="$LOGS/test-$t-$e.txt"
      [ ! -f "$log" ] || continue
      dir="$CACHE/round-7/test/$t-$e"
      rm -rf "$dir"
      mkdir -p "$dir"
      git -C "$REPO" archive "r7-$t-$e" | tar -x -C "$dir"
      project="r7test$(echo "$t$e" | tr -d '-' | tr 'A-Z' 'a-z')"
      began=$(date +%s)
      code=0
      (cd "$dir" && env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
        KUBECONFIG=/dev/null COMPOSE_PROJECT_NAME="$project" bash -c "$(setupcmd "$t") && $(testcmd "$t")") > "$log" 2>&1 || code=$?
      echo "$t $e $(git -C "$REPO" rev-parse --short "r7-$t-$e") exit=$code $(( $(date +%s) - began ))s" | tee -a "$LOGS/tests.txt"
    done
  done
}

status() {
  for t in $TOOLS; do
    line="$t:"
    for e in start A B C; do
      if tagged "$t" "$e"; then line="$line $e=$(git -C "$REPO" rev-parse --short "r7-$t-$e")"; fi
    done
    echo "$line"
  done
  if [ -f "$LOGS/tests.txt" ]; then echo; cat "$LOGS/tests.txt"; fi
}

case "${1:-}" in
  start) start ;;
  tag) shift; tag "$@" ;;
  tests) tests ;;
  status) status ;;
  *) echo "usage: $0 start | tag <tool> <A|B|C> | tests | status" >&2; exit 1 ;;
esac
