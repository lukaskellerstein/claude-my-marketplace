#!/bin/bash
# spexrun.sh — run one headless Claude Code session against the test repo and
# save its raw JSON. Used for the spex-ecommerce measurements (docs/spex/results.md).
#
#   spexrun.sh <label> <main|wt:NAME|resume:ID> <prompt...>
#
#   main       a session on the main folder of the test repo (CLAUDE_NO_WORKTREE=1)
#   wt:NAME    a new session in the worktree NAME (claude -w NAME; the repo's
#              WorktreeCreate hook makes or adopts .worktrees/NAME)
#   resume:ID  continue session ID; the prompt is the next message of the person
#
# Environment:
#   RUN     folder for the outputs (required). Each call writes <label>.json and <label>.err.
#   REPO    the test repo (default: ~/Projects/Github/lukaskellerstein/spex-kettlebird, named spex-ecommerce until 2026-12-03)
#   PLUGIN  a plugin folder to load with --plugin-dir (default: none)
#   BUDGET  a hard cost cap in USD for this one call (--max-budget-usd; default: none)
#   MODEL   the model of the session (--model; default: the CLI's default, which can change)
#   EFFORT  the effort of the session (--effort; default: the person's own default)
#   SETTINGS  more settings as JSON (--settings), for example '{"outputStyle":"default"}'
#
# To resume a session that runs in a worktree, first write that worktree's path to
# $RUN/cwd-<session id>. Without that file, resume runs on the main folder.
#
# Run it outside the Claude Code sandbox: a nested `claude -p` writes ~/.claude and calls the API.
# The cost in the JSON is cumulative for the session, so after a resume read the last file only.
set -u
: "${RUN:?set RUN to a folder for the outputs}"
REPO=${REPO:-$HOME/Projects/Github/lukaskellerstein/spex-kettlebird}
label=$1; mode=$2; shift 2; prompt="$*"
mkdir -p "$RUN"; cd "$REPO" || exit 1

# auto mode: closest to how the owner works. ps: a nested agent listed every process of
# the machine outside the sandbox. ScheduleWakeup: a pending wakeup keeps `claude -p`
# alive for up to 30 minutes after the work is done.
common=(--output-format json --permission-mode auto --disallowedTools "Bash(ps:*)" "ScheduleWakeup")
[ -n "${PLUGIN-}" ] && common+=(--plugin-dir "$PLUGIN")
[ -n "${BUDGET-}" ] && common+=(--max-budget-usd "$BUDGET")
[ -n "${MODEL-}" ] && common+=(--model "$MODEL")
[ -n "${EFFORT-}" ] && common+=(--effort "$EFFORT")
[ -n "${SETTINGS-}" ] && common+=(--settings "$SETTINGS")

case "$mode" in
  main)     CLAUDE_NO_WORKTREE=1 command claude -p "$prompt" "${common[@]}" ;;
  wt:*)     command claude -w "${mode#wt:}" -p "$prompt" "${common[@]}" ;;
  resume:*) id=${mode#resume:}
            if [ -f "$RUN/cwd-$id" ]; then cd "$(cat "$RUN/cwd-$id")" && command claude -p --resume "$id" "$prompt" "${common[@]}"
            else CLAUDE_NO_WORKTREE=1 command claude -p --resume "$id" "$prompt" "${common[@]}"; fi ;;
  *)        echo "unknown mode: $mode" >&2; exit 2 ;;
esac < /dev/null > "$RUN/$label.json" 2> "$RUN/$label.err"
echo "exit $? · $(date '+%H:%M:%S')"

python3 - "$RUN/$label.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception as e:
    print("no JSON:", e); print(open(sys.argv[1]).read()[:2000]); sys.exit()
print(f"session {d.get('session_id')} · {d.get('total_cost_usd', 0):.2f} USD (cumulative) · turns {d.get('num_turns')} · denials {len(d.get('permission_denials', []))}")
for x in d.get("permission_denials", []):
    print("  denied:", json.dumps(x)[:300])
print("----"); print(d.get("result", ""))
PY
[ -s "$RUN/$label.err" ] && { echo "---- stderr"; head -c 1500 "$RUN/$label.err"; }
exit 0
