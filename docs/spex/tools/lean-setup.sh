#!/bin/bash
# lean-setup.sh — two worktrees for the lean test of round 5 (2026-12-02):
#   spex4.1-lean   spex 4.1 with the lean build skill (~/.cache/spex-bench/spex-4.1-lean),
#                  /spex:build all in one session
#   plain-answers  plain Claude Code, with the owners' answer sheet in its first message,
#                  as the bar for the same product
# Both start from f69a2d6, like every round 5 tool. The run sheet: docs/spex/data/round-5/lean/README.md.
#
# Run it yourself, outside the sandbox:
#   bash ~/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/tools/lean-setup.sh
# bash 3.2 (macOS).
set -eu

REPO="$HOME/Projects/Github/lukaskellerstein/spex-kettlebird"
CACHE="$HOME/.cache/spex-bench"
BASE=f69a2d6
LEAN="$CACHE/spex-4.1-lean"

cd "$REPO"
[ -f "$LEAN/skills/build/SKILL.md" ] || { echo "missing $LEAN" >&2; exit 1; }

for t in spex4.1-lean plain-answers; do
  wt="$REPO/.worktrees/$t"
  [ ! -e "$wt" ] || { echo "$wt exists already" >&2; exit 1; }
  git worktree add -q -b "whole/$t" "$wt" "$BASE"
  mkdir -p "$CACHE/round-5/memory/$t" "$wt/.claude"
  printf '{\n  "autoMemoryDirectory": "%s"\n}\n' "$CACHE/round-5/memory/$t" > "$wt/.claude/settings.local.json"
  echo "made .worktrees/$t (branch whole/$t)"
done

# spex: its own ticket database. bd init commits its own files.
(cd "$REPO/.worktrees/spex4.1-lean" && BEADS_DIR="$PWD/.beads" bd init --non-interactive --skip-hooks --prefix kb >/dev/null) \
  && echo "bd init in spex4.1-lean"

# The same for both: Sonnet 5.5, effort medium (your default is now xhigh), auto mode,
# no service keys, no cluster, a port of its own.
KEYS="env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY KUBECONFIG=/dev/null"
FLAGS="--model claude-sonnet-5-5 --effort medium --permission-mode auto"
echo
echo "Start commands, one terminal each:"
echo
echo "[spex4.1-lean]"
echo "cd $REPO/.worktrees/spex4.1-lean && $KEYS PORT=4607 claude $FLAGS --plugin-dir $LEAN"
echo
echo "[plain-answers]"
echo "cd $REPO/.worktrees/plain-answers && $KEYS PORT=4608 claude $FLAGS"
