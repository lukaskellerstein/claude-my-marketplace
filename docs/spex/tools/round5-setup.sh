#!/bin/bash
# round5-setup.sh — clear the test repo's old worktrees and make one fresh worktree per
# tool for round 5: the whole Kettlebird idea, end to end, one terminal per tool.
# The brief and the prompts: docs/spex/data/round-5/BRIEF.md.
#
# Run it yourself, outside the sandbox (it pushes, installs and removes worktrees):
#   bash ~/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/tools/round5-setup.sh
#
# Every old worktree goes; its branch stays. main and the run branches are never changed.
# A worktree is named after its tool (.worktrees/plain). Its branch is whole/<tool>, because
# branches like plain/001-store-catalog already exist, and git cannot also have a branch "plain".
# bash 3.2 (macOS).
set -eu

REPO="$HOME/Projects/Github/lukaskellerstein/spex-kettlebird"
MARKET="$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace"
BASE=f69a2d6                       # rounds 3 and 4 started here: main + "commit when a part is done"
CACHE="$HOME/.cache/spex-bench"    # tool copies and the memory folders, outside every repo
TOOLS="plain beads spex4 speckit bmad superpowers"
W="$REPO/.worktrees"

cd "$REPO"
[ "$(git branch --show-current)" = main ] || { echo "the main folder must be on main" >&2; exit 1; }

echo "== 1. Save what the old worktrees still hold"
if [ -d "$W/bmad-full" ] && [ -n "$(git -C "$W/bmad-full" status --porcelain)" ]; then
  git -C "$W/bmad-full" add -A
  git -C "$W/bmad-full" commit -q -m "wip: story 1.3 review fixes; the run was stopped at its cost cap"
fi
if [ -d "$W/gsd/001-store-catalog" ] && [ -n "$(git -C "$W/gsd/001-store-catalog" status --porcelain)" ]; then
  git -C "$W/gsd/001-store-catalog" add -A
  git -C "$W/gsd/001-store-catalog" commit -q -m "wip: GSD state at the stop; it wrote no app code"
fi
for b in beads-full bmad-full gsd/001-store-catalog plain2-full; do
  git push -q -u origin "$b" && echo "pushed $b"
done

echo "== 2. Remove every worktree under .worktrees (the branches stay)"
git worktree list --porcelain | awk '/^worktree /{print $2}' | grep "/.worktrees/" | while read -r wt; do
  git worktree remove --force "$wt" && echo "removed ${wt#$REPO/}"
done
git worktree prune
find "$W" -mindepth 1 -type d -empty -delete 2>/dev/null || true
left=$(find "$W" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l | tr -d ' ')
[ "$left" = 0 ] || { echo "something is still in .worktrees; look before you go on:" >&2; ls -la "$W" >&2; exit 1; }

echo "== 3. One fresh worktree per tool, from $BASE, each with its own memory folder"
for t in $TOOLS; do
  git worktree add -q -b "whole/$t" "$W/$t" "$BASE"
  mkdir -p "$CACHE/round-5/memory/$t" "$W/$t/.claude"
  printf '{\n  "autoMemoryDirectory": "%s"\n}\n' "$CACHE/round-5/memory/$t" > "$W/$t/.claude/settings.local.json"
  echo "made .worktrees/$t (branch whole/$t)"
done

echo "== 4. Install the tools into their worktrees (no model session, no tokens)"
# Beads and spex 4.0: a ticket database of their own. bd init commits its own files.
for t in beads spex4; do
  (cd "$W/$t" && BEADS_DIR="$PWD/.beads" bd init --non-interactive --skip-hooks --prefix kb >/dev/null) \
    && echo "bd init in $t" || echo "WARNING: bd init failed in $t"
done
# spex 4.0: a frozen copy of the plugin, so later edits do not change the run.
rm -rf "$CACHE/spex-4.0" && mkdir -p "$CACHE/spex-4.0" && cp -R "$MARKET/plugins/spex/." "$CACHE/spex-4.0/"
echo "froze spex 4.0 in $CACHE/spex-4.0"
# spec-kit 1.2.5 (the installed specify CLI): it writes its skills and scripts into the project.
(cd "$W/speckit" \
  && specify init --here --force --non-interactive --integration claude --script sh \
  && git add -A && git commit -q -m "setup: spec-kit 1.2.5") \
  && echo "spec-kit set up in speckit" || echo "WARNING: spec-kit setup failed; run specify init by hand in .worktrees/speckit"
# BMAD 7.1.0: it writes its skills into the project (its own "bmad setup" comes in the terminal).
(cd "$W/bmad" \
  && npx -y bmad-method@7.1.0 install -m method -t claude-code -y --no-telemetry \
  && git add -A && git commit -q -m "setup: BMAD 7.1.0") \
  && echo "BMAD set up in bmad" || echo "WARNING: BMAD setup failed; run its install by hand in .worktrees/bmad"
# Superpowers 7.0.2: a plugin folder outside the repo, loaded only in its own terminal.
[ -d "$CACHE/superpowers-7.0.2" ] || git clone -q --depth 1 --branch v7.0.2 https://github.com/obra/superpowers.git "$CACHE/superpowers-7.0.2"
echo "Superpowers 7.0.2 in $CACHE/superpowers-7.0.2"

echo
echo "== 5. Ready. One terminal per tool; the first messages are in the brief."
port=4601
for t in $TOOLS; do
  extra=""
  [ "$t" = spex4 ] && extra=" --plugin-dir $CACHE/spex-4.0"
  [ "$t" = superpowers ] && extra=" --plugin-dir $CACHE/superpowers-7.0.2"
  echo
  echo "[$t]"
  echo "cd $REPO && env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY KUBECONFIG=/dev/null PORT=$port claude -w $t --model claude-sonnet-5-5 --permission-mode auto$extra"
  port=$((port + 1))
done
