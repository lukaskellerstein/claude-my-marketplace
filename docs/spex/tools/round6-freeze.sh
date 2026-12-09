#!/bin/bash
# round6-freeze.sh — freeze the six results of round 6, so a later round can start from them a second time.
#
# Run it outside the sandbox:
#   bash ~/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/tools/round6-freeze.sh
#
# 1. A tag r6-<tool> at the commit that Code Judge scored (data/round-6/code-judge/run/<tool>.yaml). The branch
#    whole/<tool> moves when a later round commits on it. The tag does not. Nothing is pushed.
# 2. A copy of what git does not hold in the worktree, in ~/.cache/spex-bench/round-6/freeze/<tool>.tgz, with the
#    list of its files in <tool>.txt: every file that git ignores or that is not committed, without the folders that
#    an install or a test run makes again. That is the Beads database of spex and spex-lean (their tickets), the
#    spex block in spex-lean's CLAUDE.md, spec-kit's .specify/feature.json, Superpowers' .superpowers/, BMAD's own
#    state, and each .claude/settings.local.json.
# 3. The same copies in git, so they do not live only in a cache folder: one commit with no parent that holds the
#    six archives and their lists, under the tag r6-state. It is on no branch, and it touches no worktree.
#    The tickets are not committed on the branch of the tool: Beads keeps its database out of git on purpose
#    (.beads/.gitignore), a tracked database changes with every `bd` call, and the branch must stay at the commit
#    that Code Judge scored.
#
# Safe to run again: a tag or a copy that exists stays as it is.
# To go back to round 6 in one worktree (it throws away what came after):
#   git -C .worktrees/<tool> checkout whole/<tool> && git -C .worktrees/<tool> reset --hard r6-<tool>
#   rm -rf .worktrees/<tool>/.beads/embeddeddolt .worktrees/<tool>/.beads/backup     (spex and spex-lean only)
#   git show r6-state:<tool>.tgz | tar -xz -C .worktrees/<tool>
# bash 3.2 (macOS).
set -eu

REPO="$HOME/Projects/Github/lukaskellerstein/spex-songthrush"
OUT="$HOME/.cache/spex-bench/round-6/freeze"
W="$REPO/.worktrees"
TOOLS="plain speckit superpowers spex-lean spex bmad"
# Folders that an install or a test run makes again.
AGAIN='(^|/)(node_modules|\.venv|__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache|dist|build|\.vite|test-results|playwright-report|[^/]*\.egg-info|coverage|\.coverage)/?$'

scored() { case "$1" in
  plain) echo ffec5cedd0ee297d94187e6e6fad1944537069c0 ;;
  speckit) echo a7081e692fa67e89f414c5a5ed7dc7df949df8a4 ;;
  superpowers) echo 8ee05b6bfffb29575f1e4ec9a0a1ad0485c876bd ;;
  spex-lean) echo c688e881a9161e3071d3e6a62e1d12018ce7eab3 ;;
  spex) echo e3c6a92924765673d5180297303d33da877da293 ;;
  bmad) echo 85f5b7193bb98df70fc09619da53c47df7c2ae29 ;; esac; }

mkdir -p "$OUT"
for t in $TOOLS; do
  wt="$W/$t"
  [ -d "$wt" ] || { echo "$t: no worktree $wt" >&2; exit 1; }
  head="$(git -C "$wt" rev-parse HEAD)"
  [ "$head" = "$(scored "$t")" ] || { echo "$t: HEAD is $head, but round 6 scored $(scored "$t"). It is too late to freeze this worktree from its files: look before you go on." >&2; exit 1; }
  if git -C "$REPO" rev-parse -q --verify "refs/tags/r6-$t" >/dev/null; then
    [ "$(git -C "$REPO" rev-parse "r6-$t^{commit}")" = "$head" ] || { echo "$t: the tag r6-$t is not at the scored commit" >&2; exit 1; }
    line="$t: tag r6-$t was there"
  else
    git -C "$REPO" tag "r6-$t" "$head"
    line="$t: tagged r6-$t at $(echo "$head" | cut -c1-7)"
  fi
  if [ -f "$OUT/$t.tgz" ]; then
    line="$line, the copy was there"
  else
    git -C "$wt" status --porcelain --ignored | sed 's/^.. //' | grep -v -E "$AGAIN" > "$OUT/$t.txt" || true
    (cd "$wt" && COPYFILE_DISABLE=1 tar -czf "$OUT/$t.tgz" -T "$OUT/$t.txt")
    line="$line, copied $(wc -l < "$OUT/$t.txt" | tr -d ' ') paths ($(du -h "$OUT/$t.tgz" | cut -f1 | tr -d ' '))"
  fi
  echo "$line"
done

if git -C "$REPO" rev-parse -q --verify refs/tags/r6-state >/dev/null; then
  echo "the copies were in git already (tag r6-state)"
else
  cat > "$OUT/README.md" <<'TXT'
# Round 6, frozen: what git does not hold in the worktrees

Each `<tool>.tgz` is a copy of the files that git ignores, or that were not committed, in
`.worktrees/<tool>` at the end of round 6, without the folders that an install or a test run makes
again. `<tool>.txt` lists its paths. The code of each result is the tag `r6-<tool>`.

| Tool | In the copy |
|:--|:--|
| spex-lean, spex | `.beads/embeddeddolt/` and `.beads/backup/`: the Beads database with the tickets. For spex-lean also `CLAUDE.md` with the spex block, which round 6 never committed |
| speckit | `.specify/feature.json` |
| superpowers | `.superpowers/` |
| bmad | `_bmad/custom/*.user.toml`, `_bmad/render/`, `data/` |
| every tool | `.claude/settings.local.json` |

The tickets are not committed on the branch of the tool. Beads keeps its database out of git on
purpose (`.beads/.gitignore`), a tracked database changes with every `bd` call, and the branch
stays at the commit that Code Judge scored.

To take one worktree back to round 6 (it throws away what came after):

    git -C .worktrees/<tool> checkout whole/<tool>
    git -C .worktrees/<tool> reset --hard r6-<tool>
    rm -rf .worktrees/<tool>/.beads/embeddeddolt .worktrees/<tool>/.beads/backup    # spex and spex-lean only
    git show r6-state:<tool>.tgz | tar -xz -C .worktrees/<tool>
TXT
  idx="$OUT/.index"
  rm -f "$idx"
  for f in "$OUT"/README.md "$OUT"/*.tgz "$OUT"/*.txt; do
    blob="$(git -C "$REPO" hash-object -w "$f")"
    GIT_INDEX_FILE="$idx" git -C "$REPO" update-index --add --cacheinfo "100644,$blob,$(basename "$f")"
  done
  tree="$(GIT_INDEX_FILE="$idx" git -C "$REPO" write-tree)"
  commit="$(git -C "$REPO" commit-tree "$tree" -m "Round 6, frozen: the state that git does not hold in the worktrees (Beads tickets of spex, and others)")"
  git -C "$REPO" tag r6-state "$commit"
  rm -f "$idx"
  echo "committed the copies: tag r6-state at $(echo "$commit" | cut -c1-7)"
fi
echo
echo "The copies: $OUT, and in git: git -C $REPO show --stat r6-state"
