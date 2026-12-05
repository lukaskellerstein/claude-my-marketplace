#!/bin/bash
# round6-setup.sh — one worktree per tool for round 6: the whole Songthrush idea, end to end.
# The brief and the first message: docs/spex/data/round-6/BRIEF.md.
#
# Run it yourself, outside the sandbox:
#   bash ~/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/tools/round6-setup.sh plain spex speckit bmad superpowers
# Tools: plain spex speckit bmad superpowers, and beads later. spex-lean (2026-12-04): spex 4.2 again, all epics in one `/spex:build all` session.
#
# Every worktree starts from the tag run-base (IDEA.md, CLAUDE.md, .claude/), never from main: the
# README on main names the stack and the planning claim, which no tool may read. run-base holds
# only a one-line README stub; the setup removes it too, so no worktree has a README.md.
# Every session runs with the default output style, not the owner's own.
# bash 3.2 (macOS).
set -eu

REPO="$HOME/Projects/Github/lukaskellerstein/spex-songthrush"
CACHE="$HOME/.cache/spex-bench"
SPEX="$CACHE/spex-4.2"                # spex 4.1 lean plus the rule for a build that differs from the plan, frozen on 2026-12-03
SUPER="$CACHE/superpowers-7.0.2"
W="$REPO/.worktrees"

[ $# -ge 1 ] || { echo "usage: $0 plain spex" >&2; exit 1; }
cd "$REPO"
[ "$(git branch --show-current)" = main ] || { echo "the main folder must be on main" >&2; exit 1; }
git rev-parse -q --verify run-base >/dev/null || { echo "no tag run-base" >&2; exit 1; }
# bd init copies tickets from origin when origin holds refs/dolt/*, so a new run would start
# with an old plan. Stop if any are there.
[ -z "$(git ls-remote origin 'refs/dolt/*')" ] || { echo "origin holds refs/dolt/*: look before you go on" >&2; exit 1; }

for t in "$@"; do
  case "$t" in plain|spex|spex-lean|beads|superpowers|speckit|bmad) ;; *) echo "unknown tool: $t" >&2; exit 1 ;; esac
  wt="$W/$t"
  [ ! -e "$wt" ] || { echo "$wt exists already" >&2; exit 1; }
  git worktree add -q -b "whole/$t" "$wt" run-base
  (cd "$wt" && git rm -q README.md && git commit -q -m "setup: no README; the tool writes its own")
  # Its own auto-memory folder, so no tool reads another tool's notes.
  mkdir -p "$CACHE/round-6/memory/$t" "$wt/.claude"
  printf '{\n  "autoMemoryDirectory": "%s"\n}\n' "$CACHE/round-6/memory/$t" > "$wt/.claude/settings.local.json"
  case "$t" in
    spex|spex-lean|beads)
      (cd "$wt" && BEADS_DIR="$wt/.beads" bd init --non-interactive --skip-hooks --prefix st >/dev/null) ;;
    speckit)
      (cd "$wt" && specify init --here --force --non-interactive --integration claude --script sh \
        && git add -A && git commit -q -m "setup: spec-kit 1.2.5") ;;
    bmad)
      (cd "$wt" && npx -y bmad-method@7.1.0 install -m method -t claude-code -y --no-telemetry \
        && git add -A && git commit -q -m "setup: BMAD 7.1.0") ;;
    superpowers)
      [ -d "$SUPER" ] || git clone -q --depth 1 --branch v7.0.2 https://github.com/obra/superpowers.git "$SUPER" ;;
  esac
  echo "made .worktrees/$t (branch whole/$t)"
done

echo
echo "Start commands, one terminal each. The first message is in the brief."
for t in "$@"; do
  case "$t" in plain) port=4701 ;; spex) port=4702 ;; speckit) port=4703 ;; bmad) port=4704 ;; superpowers) port=4705 ;; beads) port=4706 ;; spex-lean) port=4707 ;; esac
  extra=""
  case "$t" in spex|spex-lean) extra=" --plugin-dir $SPEX" ;; esac
  [ "$t" = superpowers ] && extra=" --plugin-dir $SUPER"
  echo
  echo "[$t]"
  echo "cd $W/$t && env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY KUBECONFIG=/dev/null PORT=$port claude --model claude-sonnet-5-5 --effort medium --permission-mode auto --settings '{\"outputStyle\":\"default\"}'$extra"
done
