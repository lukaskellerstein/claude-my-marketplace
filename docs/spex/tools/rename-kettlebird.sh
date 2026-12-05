#!/bin/bash
# rename-kettlebird.sh — rename the test repo spex-ecommerce to spex-kettlebird, on GitHub and on
# this Mac. The project in it is Kettlebird; the next test project is spex-songthrush.
#
# First close every terminal, editor and Claude session that works in spex-ecommerce: moving the
# folder breaks them. Then run it yourself, outside the sandbox:
#   bash ~/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/tools/rename-kettlebird.sh
#
# What it does:
#   1. stops if any process still works in the folder
#   2. commits what each tool left uncommitted, as it is (the state that Code Judge scored),
#      and pushes the round 5 branches whole/*, which today exist only on this Mac
#   3. renames the repo on GitHub (GitHub sends the old address on to the new one)
#   4. moves the folder and repairs the links between the main folder and its worktrees
#   5. copies the Claude Code memory of the folder to the new path
# bash 3.2 (macOS).
set -eu

G="$HOME/Projects/Github/lukaskellerstein"
OLD="$G/spex-ecommerce"
NEW="$G/spex-kettlebird"
NAME=spex-kettlebird

[ -d "$OLD" ] || { echo "no $OLD" >&2; exit 1; }
[ ! -e "$NEW" ] || { echo "$NEW exists already" >&2; exit 1; }

echo "== 1. Nothing may still work in the folder"
busy=$(lsof -a -d cwd -Fn 2>/dev/null | grep -c "^n$OLD" || true)
if [ "$busy" != 0 ]; then
  echo "$busy processes still work in $OLD. Close these terminals and sessions, then run this again:" >&2
  lsof -a -d cwd 2>/dev/null | grep "$OLD" >&2
  exit 1
fi

cd "$OLD"
echo "== 2. Save round 5"
git worktree list --porcelain | awk '/^worktree /{print $2}' | while read -r wt; do
  [ "$wt" = "$OLD" ] && continue
  if [ -n "$(git -C "$wt" status --porcelain)" ]; then
    git -C "$wt" add -A
    git -C "$wt" commit -q -m "wip: the state at the end of round 5, as the tool left it (scored as is)"
    echo "committed ${wt#"$OLD"/}"
  fi
done
for b in $(git for-each-ref --format='%(refname:short)' refs/heads/whole/); do
  git push -q -u origin "$b" && echo "pushed $b"
done

echo "== 3. Rename on GitHub"
gh repo rename "$NAME" -R lukaskellerstein/spex-ecommerce --yes

echo "== 4. Move the folder"
cd "$G"
mv "$OLD" "$NEW"
cd "$NEW"
git worktree repair .worktrees/*
git remote set-url origin "https://github.com/lukaskellerstein/$NAME.git"

echo "== 5. Claude Code memory of the folder"
P="$HOME/.claude/projects"
o="$P/$(printf '%s' "$OLD" | sed 's#[/.]#-#g')"
n="$P/$(printf '%s' "$NEW" | sed 's#[/.]#-#g')"
if [ -d "$o/memory" ] && [ ! -e "$n/memory" ]; then
  mkdir -p "$n" && cp -R "$o/memory" "$n/memory" && echo "copied $(ls "$n/memory" | wc -l | tr -d ' ') memory files"
fi

echo "== Check"
git worktree list
git status -sb | head -1
(cd .worktrees/spex4.1-lean && bd where | head -1)
echo
echo "Done: $NEW"
echo "The Python environments in the worktrees (.venv) still name the old path in their scripts."
echo "Make them again only if you run one of those projects again."
