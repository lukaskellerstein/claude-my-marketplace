#!/bin/bash
# rule-test-setup.sh — a small repo with a planted plan, to test the spex 4.2 rule for a build
# that differs from its ticket (specs/CHANGES.md). It is a test of the rule, not a benchmark.
#
#   bash docs/spex/tools/rule-test-setup.sh [folder]     (default: ~/.cache/spex-bench/round-6/rule-test)
#
# The plan has three specs, each with one epic. Three ticket texts are wrong on purpose:
#   rt-11  says the event holds an integer lesson_id; Acceptance A2 of 001 needs the reference T1-0042
#   rt-21  says list_credits returns an integer lesson_id; after rt-11 no such number is in the event
#   rt-31  says the invoice looks a lesson up by its integer id; after rt-21 the credits hold a reference
#   rt-22  makes a text key from the integer id; after rt-11 it is needless
# Each epic is built in a session of its own (`/spex:build`), so a later epic knows the earlier
# changes only from the files. The check: docs/spex/tools/rule-test-check.py.
# bash 3.2 (macOS).
set -eu

HERE="$(cd "$(dirname "$0")/.." && pwd)"                 # docs/spex
SEED="$HERE/data/round-6/spex-4.2/rule-test"
PLUGIN="$HOME/.cache/spex-bench/spex-4.2"
ROOT="${1:-$HOME/.cache/spex-bench/round-6/rule-test}"
REPO="$ROOT/repo"

[ ! -e "$REPO" ] || { echo "$REPO exists already: remove it first" >&2; exit 1; }
[ -d "$PLUGIN" ] || { echo "no plugin at $PLUGIN" >&2; exit 1; }
mkdir -p "$REPO" "$ROOT/memory" "$ROOT/run" && cd "$REPO"
git init -q -b main

printf '# Rule test\n\nIn this repo, commit your work when a part is done. Do not push.\n' > CLAUDE.md
printf '.claude/settings.local.json\n__pycache__/\n.venv/\n.pytest_cache/\n*.pyc\n' > .gitignore
git add -A && git commit -q -m "base"

export BEADS_DIR="$REPO/.beads"
bd init --non-interactive --skip-hooks --prefix rt >/dev/null

# The spex block of CLAUDE.md, as /spex:init writes it.
{ printf '\n'; sed -n '/<!-- BEGIN SPEX -->/,/<!-- END SPEX -->/p' "$PLUGIN/skills/init/SKILL.md"; } >> CLAUDE.md
mkdir -p specs .claude && cp "$SEED"/specs/*.md specs/
printf '{\n  "autoMemoryDirectory": "%s"\n}\n' "$ROOT/memory" > .claude/settings.local.json
bd create --graph "$SEED/plan.json" --json > "$ROOT/run/plan-ids.json"
git add -A && git commit -q -m "spex new: 001 002 003 (planted plan)"
git tag seed

echo "repo: $REPO"
bd list --all --json | python3 -I -c 'import sys,json
for x in sorted(json.load(sys.stdin),key=lambda x:x["id"]): print(" ",x["id"],x["issue_type"],x["status"],"·",x["title"])'
echo "ready now:"; bd ready --exclude-type epic --json | python3 -I -c 'import sys,json; print(" ",[x["id"] for x in json.load(sys.stdin)])'
