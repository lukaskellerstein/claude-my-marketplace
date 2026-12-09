#!/bin/bash
# round7-judge.sh — the Code Judge scores of round 7: one whole score for each tool at its tag r7-<tool>-C, with
# Code Judge 0.2 (rubric 2), Sonnet 5.5, effort medium, the default output style and the task file
# data/round-7/code-judge/songthrush-r7.yaml (66 items). The run sheet: data/round-7/BRIEF.md, "At the end".
#
# Run it yourself, outside the sandbox, when no tool session runs:
#   round7-judge.sh score <tool> [<tool> [<tool>]]   build the images, then one score for each tool, in parallel.
#                                                     At most three at a time. About 1 to 1.5 hours.
#   round7-judge.sh resume <tool>                     finish a score that was cut off after its wave 1 agents
#   round7-judge.sh remove <tool> [<tool> ...]        take a score away: its results, work folders, logs and
#                                                     containers. After that the tool can be scored again.
#   round7-judge.sh code <event> <tool> [<tool> ...]  judge only the Code angle of the tree at r7-<tool>-<event>
#                                                     (start = the round 6 result), one tool after the other.
#                                                     No Docker, no product run. A few minutes and about 1.2 USD a tool.
# Tools: plain speckit superpowers spex-lean.
#
# What it reads and never changes:
#   data/round-7/code-judge/<tool>.yaml        the result files (tree = the tag r7-<tool>-C, cost of the three events)
#   data/round-7/code-judge/songthrush-r7.yaml the task file
#   the tags r7-<tool>-C in spex-songthrush
# What it writes, and nothing else:
#   data/round-7/code-judge/run/<tool>/        the results, without the judge's copies of the code and without pictures
#   data/round-7/code-judge/run/logs/          build-<tool>.txt, cj-<tool>.json (cost, session id), cj-<tool>.err,
#                                              run-cj-<tool>.txt
#   ~/.cache/spex-bench/round-7/judge/<tool>/          the judge's OUT folder, with its copies of the code
#   ~/.cache/spex-bench/round-7/judge/session-<tool>/  the folder the judge session runs in. Round 6 ran its judges in
#                                              the record folder, and reproducers left files there (C1.png, out.txt).
#   ~/.cache/spex-bench/round-7/judge-src/<tool>/      the tree at the tag, for the image build before the judge
#   Docker: the compose project cj7<tool>. Its containers and volumes are removed at the end; its images stay.
#   ~/.claude/projects/<the path of the session folder>/   the session files of the judges (Claude Code writes them)
#   code mode: data/round-7/code-judge/run/code-<event>/<tool>/ and ~/.cache/spex-bench/round-7/judge/code-<event>/
#
# Why the code mode: round 6 judged Code with Code Judge 0.1.0 on 2026-12-04, round 7 with 0.2.0. Superpowers' Code
# went from 59.1 to 71.6, a level higher on 9 of 20 lines, though its three events only added code (778 lines in,
# 52 out; `ops` got 25 lines and still rose). So the start trees get the Code judges again, with the plugin of the
# round 7 scores, and Code is compared start against C from one version. The other angles do not move this way:
# the scripts compute them, or they run on the product.
#
# - Each judge gets its own compose project (cj7<tool>) and port: 4731 plain, 4733 speckit, 4735 superpowers,
#   4737 spex-lean. These are the ports of the result files' health URLs.
# - At most three at a time: with five at once in round 6, the Podman VM lost its DNS (round 6 RESULTS.md, limits).
# - The images are built before the judge, so the judge's install only rebuilds from the cache.
# bash 3.2 (macOS).
set -u

M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
S=$M/docs/spex/data/round-7/code-judge         # result files and task file
OUTS=$S/run                                     # the results in the repo
LOGS=$OUTS/logs
SONG=$HOME/Projects/Github/lukaskellerstein/spex-songthrush
WORK=$HOME/.cache/spex-bench/round-7/judge      # OUT folders with the code, and the session folders
SRC=$HOME/.cache/spex-bench/round-7/judge-src   # a clean copy of each tree, for the image build
TOOLS="plain speckit superpowers spex-lean"
mkdir -p "$LOGS" "$WORK" "$SRC"

known() { case " $TOOLS " in *" $1 "*) ;; *) echo "unknown tool: $1 (one of: $TOOLS)" >&2; exit 1 ;; esac; }
port() { case $1 in plain) echo 4731 ;; speckit) echo 4733 ;; superpowers) echo 4735 ;; spex-lean) echo 4737 ;; esac; }
pvar() { case $1 in spex-lean) echo WEB_PORT ;; *) echo SONGTHRUSH_PORT ;; esac; }
# $1 the tool, $2 the folder with its compose file
down() { [ -d "$2" ] && (cd "$2" && COMPOSE_PROJECT_NAME=cj7$1 docker compose down -v --remove-orphans > /dev/null 2>&1); }

# The ref of the result file must be the tag r7-<tool>-C.
check_ref() {
  local t=$1 want got
  want=$(git -C "$SONG" rev-parse -q --verify "refs/tags/r7-$t-C^{commit}") || { echo "$t: no tag r7-$t-C. Run tools/round7.sh tag $t C first." >&2; return 1; }
  got=$(sed -n 's/^tree:.*ref: *\([0-9a-f]*\).*/\1/p' "$S/$t.yaml")
  [ "$got" = "$want" ] || { echo "$t: $S/$t.yaml names $got, but r7-$t-C is $want" >&2; return 1; }
}

build() {
  local t=$1
  rm -rf "$SRC/$t" && mkdir -p "$SRC/$t" && git -C "$SONG" archive "r7-$t-C" | tar -x -C "$SRC/$t" || return 1
  (cd "$SRC/$t" && COMPOSE_PROJECT_NAME=cj7$t docker compose build > "$LOGS/build-$t.txt" 2>&1)
}

# One headless judge session. $1 the tool, $2 the label of the log, $3 the prompt, $4 the folder it runs in (default
# session-<tool>; the code mode has its own, so it can run next to a score of the same tool).
session() {
  local t=$1 dir=$WORK/${4:-session-$1}
  mkdir -p "$dir"
  env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
    COMPOSE_PROJECT_NAME=cj7$t "$(pvar $t)=$(port $t)" KUBECONFIG=/dev/null \
    RUN=$LOGS REPO=$dir PLUGIN=$M/plugins/code-judge BUDGET=40 MODEL=claude-sonnet-5-5 EFFORT=medium \
    SETTINGS='{"outputStyle":"default"}' \
    bash $M/docs/spex/tools/spexrun.sh "$2" main "$3" > "$LOGS/run-$2.txt" 2>&1
  echo "$(date '+%H:%M') judged $t: $(grep -m1 -o '[0-9.]* USD (cumulative)' "$LOGS/run-$2.txt")"
}

# Copy the results into the repo, without the code and without pictures, and print the total.
keep() {
  local t=$1
  [ -f "$WORK/$t/scorecard.md" ] || { echo "   NO SCORECARD for $t. Read $LOGS/run-cj-$t.txt, then: $0 resume $t"; return; }
  rsync -a --delete --exclude clean --exclude blind --exclude docs-copy --exclude docs-run --exclude '*.png' "$WORK/$t/" "$OUTS/$t/"
  node -e '
    const c = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
    if (c.partial?.length) console.log(`   NOT COMPLETE: ${c.partial.join(", ")} did not run in full. The total is not final.`);
    console.log(`   ${process.argv[2]}: total ${c.total}`);
  ' "$OUTS/$t/scorecard.json" "$t"
}

# Judge only the Code angle: prepare, the judges, check-evidence, total. $1 the event, $2 the tool.
code() {
  local e=$1 t=$2 sha out=$WORK/code-$1/$2 rf=$WORK/code-$1/$2.yaml
  sha=$(git -C "$SONG" rev-parse -q --verify "refs/tags/r7-$t-$e^{commit}") || { echo "$t: no tag r7-$t-$e" >&2; return 1; }
  # The result file of the C score, with the tree and the name of this tree. The rest is not read by these steps.
  sed -e "s/^result: .*/result: r7-$t-$e/" -e "s/\(^tree:.*ref: *\)[0-9a-f]*/\1$sha/" "$S/$t.yaml" > "$rf"
  grep -q "ref: *$sha" "$rf" || { echo "$t: could not write the result file $rf" >&2; return 1; }
  local CJ="node $M/plugins/code-judge/scripts/code-judge.mjs"
  session "$t" "cj-code-$e-$t" "You orchestrate a Code Judge run that judges only the Code angle of one tree. CJ = \`$CJ\`. The script computes every number, and the agents judge. You never read the code, never judge it, never compute a number and never fix anything.

1. \`$CJ prepare --task $S/songthrush-r7.yaml --result $rf --out $out --model claude-sonnet-5-5\`.
2. \`$CJ plan --out $out --only judge\`. Each line is \`<agent type> | <brief>\`. Start every agent of it in one message, in the foreground, each with its brief as it is. Start no other agent: no reviewer, no tester, no breaker, no docs judge.
3. \`$CJ check-evidence --out $out\`. A \`RERUN:\` line names judges: start each of them one more time with the same brief, then run \`check-evidence\` again. One more time only. Ignore every other line.
4. \`$CJ total --out $out\`.

Run no other CJ command: not runs, ship, up, breaks or docs. An agent that fails or returns nothing: do not do its job, go on. Never ScheduleWakeup, never a background agent.

Reply with the line of the Code angle from the scorecard, as it is printed, and then: Scorecard: $out/scorecard.md" "session-code-$t"
  [ -f "$out/scorecard.json" ] || { echo "   NO SCORECARD for $t at $e. Read $LOGS/run-cj-code-$e-$t.txt"; return; }
  mkdir -p "$OUTS/code-$e"
  rsync -a --delete --exclude clean --exclude blind --exclude docs-copy --exclude docs-run --exclude '*.png' "$out/" "$OUTS/code-$e/$t/"
  cp "$rf" "$OUTS/code-$e/$t.yaml"
  node -e '
    const fs = require("fs");
    const a = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
    const c = fs.existsSync(process.argv[2]) ? JSON.parse(fs.readFileSync(process.argv[2], "utf8")) : null;
    const n = Object.values(a.code?.units ?? {}).flatMap((u) => Object.values(u.criteria)).filter((x) => x.median === null).length;
    console.log(`   ${process.argv[3]} at ${process.argv[4]}: Code ${a.angles.code.score}${n ? ` (NOT COMPLETE: ${n} lines with no level)` : ""} · at C: ${c ? c.angles.code.score : "no score yet"}`);
  ' "$OUTS/code-$e/$t/scorecard.json" "$OUTS/$t/scorecard.json" "$t" "$e"
}

score() {
  session "$1" "$2" "/code-judge:score --task $S/songthrush-r7.yaml --result $S/$1.yaml --out $WORK/$1$3"
  keep "$1"
}

mode=${1:-}
[ $# -ge 1 ] && shift
case "$mode" in
  score)
    [ $# -ge 1 ] && [ $# -le 3 ] || { echo "usage: $0 score <tool> [<tool> [<tool>]]   (at most three at a time)" >&2; exit 1; }
    for t in "$@"; do
      known "$t"
      check_ref "$t" || exit 1
      [ ! -e "$WORK/$t" ] && [ ! -e "$OUTS/$t" ] || { echo "$t has a score already, and nothing is changed. To finish a cut-off score: $0 resume $t. To score again: $0 remove $t first." >&2; exit 1; }
    done
    echo "$(date '+%H:%M') build"
    for t in "$@"; do
      build "$t" && echo "$(date '+%H:%M') built $t" || { echo "$(date '+%H:%M') BUILD FAILED $t (see $LOGS/build-$t.txt)"; exit 1; }
    done
    echo "$(date '+%H:%M') score: $*"
    first=1
    for t in "$@"; do
      [ $first = 1 ] || sleep 60
      first=0
      score "$t" "cj-$t" "" &
    done
    wait
    for t in "$@"; do down "$t" "$SRC/$t"; done
    echo "$(date '+%H:%M') done. The results: $OUTS/<tool>/scorecard.md" ;;
  resume)
    t=${1:?usage: $0 resume <tool>}
    known "$t"
    [ -d "$WORK/$t/agents" ] || { echo "$t has no score to resume in $WORK/$t" >&2; exit 1; }
    down "$t" "$SRC/$t"
    score "$t" "cj-$t-resume" "

RESUME NOTE: this score is resumed. OUT is $WORK/$t. Do NOT run step 1 (prepare) or step 2 (runs, ship): their results are in OUT. Start at step 3 (CJ up --out OUT). In step 4, start ONLY the agents of the plan whose result file is missing in OUT/agents/. An agent whose file exists there is done: never start it again. This holds for the testers too: the tester n=1 writes tester-1.yaml and the tester n=2 writes tester-2.yaml. Then follow steps 5 to 10 exactly as written (step 8 starts a third tester when the checklist asks for one)."
    down "$t" "$SRC/$t" ;;
  remove)
    [ $# -ge 1 ] || { echo "usage: $0 remove <tool> [<tool> ...]" >&2; exit 1; }
    for t in "$@"; do known "$t"; done
    for t in "$@"; do
      down "$t" "$SRC/$t"
      down "$t" "$WORK/$t/clean"
      rm -rf "$WORK/$t" "$WORK/session-$t" "$SRC/$t" "$OUTS/$t"
      for f in build-$t.txt cj-$t.json cj-$t.err run-cj-$t.txt cj-$t-resume.json cj-$t-resume.err run-cj-$t-resume.txt; do rm -f "$LOGS/$f"; done
      echo "removed the score of $t. Its result file $S/$t.yaml is as it was."
    done ;;
  code)
    e=${1:-}
    case "$e" in start|A|B|C) shift ;; *) echo "usage: $0 code <start|A|B|C> <tool>..." >&2; exit 1 ;; esac
    [ $# -ge 1 ] || { echo "usage: $0 code <start|A|B|C> <tool>..." >&2; exit 1; }
    for t in "$@"; do
      known "$t"
      [ ! -e "$WORK/code-$e/$t" ] && [ ! -e "$OUTS/code-$e/$t" ] || { echo "$t has a Code run at $e already: $OUTS/code-$e/$t. Remove it and $WORK/code-$e/$t to judge again." >&2; exit 1; }
    done
    mkdir -p "$WORK/code-$e"
    for t in "$@"; do
      echo "$(date '+%H:%M') code: $t at $e"
      code "$e" "$t"
    done
    echo "$(date '+%H:%M') done. The results: $OUTS/code-$e/<tool>/scorecard.md" ;;
  *)
    echo "usage: $0 score <tool>... | resume <tool> | remove <tool>... | code <event> <tool>..." >&2
    exit 1 ;;
esac
