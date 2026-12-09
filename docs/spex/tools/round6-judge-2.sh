#!/bin/bash
# round6-judge-2.sh — the second judge run of round 6, with Code Judge 0.2 (rubric 2). Version 0.2 changes only how defects are found
# and counted: one reviewer for each slice of about 3,000 lines of code in place of one for each unit, the merger,
# and a Defects line whose budget grows with the checklist. The judges, the testers and the breaker did not change,
# and the testers are 80 to 86 % of the time of a score. So the table of round 6 needs only the defects part again.
# The first scores stay in ../run/ as they were judged.
#
# Run it outside the sandbox:
#   round6-judge-2.sh defects <tool> [<tool> ...]   only the defects part: new reviewers, reproducers and merger on
#                                          the stored run of each tool; every other result stays. About 15 minutes.
#   round6-judge-2.sh again <tool> [<tool> ...]     one more defects part of the same kind, into <tool>-b/, to see how
#                                          much two of them differ on the same code. About 10 minutes.
#   round6-judge-2.sh full <tool> [<tool> ...]      a whole second score. Not needed for the table: it shows how much
#                                          two scores of one tree differ. About 1 to 1.5 hours for a tool.
#   round6-judge-2.sh resume <tool>                 finish a full score that was cut off after its wave 1 agents
#   round6-judge-2.sh remove <tool> [<tool> ...]    take the second run of a tool away: its results, its work folder,
#                                          its logs and its containers. After that the tool can run again.
#                                          `remove <tool>-b` takes away only the result of `again`.
# Tools: plain speckit superpowers spex-lean spex bmad.
#
# What it reads and never changes:
#   data/round-6/code-judge/run/        the first scores, as judged in the round
#   data/round-6/code-judge/rubric-2/   the first scores counted again with rubric 2: the "before" of the check line.
#                                       When that folder is gone, the first score is the "before".
#   ~/.cache/spex-bench/round-6-judge-copies/run/<tool>/   the judge's own copies of the code
# What it writes, and nothing else:
#   data/round-6/code-judge/run-2/<tool>/       the results of `defects` (full-<tool>/ for `full`): a whole run folder.
#                                               New in it: agents/reviewer-slice-*.yaml, reviewer-contracts.yaml,
#                                               reproducer-*.yaml, merger.yaml, evidence/defects/, evidence.json,
#                                               scorecard.json, scorecard.md. The rest is a copy of run/<tool>/.
#                                               `again` writes the same into <tool>-b/, and its work folder is
#                                               judge-2/<tool>-b/.
#   data/round-6/code-judge/run-2/logs/         for each tool: build-<tool>.txt, cjd-<tool>.json (cost, session id),
#                                               cjd-<tool>.err, run-cjd-<tool>.txt
#   data/round-6/code-judge/run-2/.claude, .code-judge, .playwright-mcp   side folders of the judge sessions
#   ~/.cache/spex-bench/round-6/judge-2/<tool>/ the work folder of `defects`: the run with its copies of the code
#   ~/.cache/spex-bench/round-6/judge-2-src/    the trees for the image build of `full`
#   Docker: the compose project cj6b<tool>. Its containers and volumes are removed at the end; its images stay.
#   ~/.claude/projects/<the path of run-2, with - for />/   the session files of the judges (Claude Code writes them)
# To take the second run of one tool away, or before it runs again: `round6-judge-2.sh remove <tool>`.
# To take all of it away: remove run-2/ and ~/.cache/spex-bench/round-6/judge-2/.
#
# - Start with one tool alone (superpowers has the smallest tree): it is the first run of Code Judge 0.2 with agents.
# - At most three tools at a time. With five at once, the Podman VM lost its DNS and every test of BMAD failed
#   (round 6, RESULTS.md, limits).
# - `defects` works on a copy of the stored run (run/<tool>) with the judge's own copies of the code put back. The
#   work folder holds the code (about 1.2 GB for all six), so it is not in this repo. The results are copied to
#   run-2/<tool>/, without the code and without pictures.
# - `full` takes the tree from the tag r6-<tool> (tools/round6-freeze.sh).
# - Every judge: Sonnet 5.5, effort medium, the default output style, its own compose project (cj6b<tool>) and its
#   port of the first scores. `full` takes the port of run/<tool>.yaml. `defects` takes the port that the stored run
#   checks (result.start.health in run/<tool>/run.json): for spec-kit that is 4723, not 4713, because its first score
#   was finished by run-resume.sh with SPECKIT_PORT=4723.
set -u

M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
S1=$M/docs/spex/data/round-6/code-judge/run      # the first scores: result files, task file, compose-run.py, stored runs
S2=$M/docs/spex/data/round-6/code-judge/run-2    # the results and the logs of this second run
R2=$M/docs/spex/data/round-6/code-judge/rubric-2 # the first scores, counted again with rubric 2 and no new agent
SONG=$HOME/Projects/Github/lukaskellerstein/spex-songthrush
COPIES=$HOME/.cache/spex-bench/round-6-judge-copies/run   # clean, blind and docs-copy of each first score
WORK=$HOME/.cache/spex-bench/round-6/judge-2              # the run folders of `defects`, with the code
SRC=$HOME/.cache/spex-bench/round-6/judge-2-src           # a clean copy of each tree, for the image build of `full`
TOOLS="plain speckit superpowers spex-lean spex bmad"
mkdir -p "$S2/logs" "$WORK" "$SRC"

known() { case " $TOOLS " in *" $1 "*) ;; *) echo "unknown tool: $1 (one of: $TOOLS)" >&2; exit 1 ;; esac; }
port() { case $1 in plain) echo 4711 ;; spex) echo 4712 ;; speckit) echo 4713 ;; bmad) echo 4714 ;; superpowers) echo 4715 ;; spex-lean) echo 4716 ;; esac; }
pvar() { case $1 in bmad) echo GATEWAY_PORT ;; spex-lean) echo WEB_PORT ;; *) echo SONGTHRUSH_PORT ;; esac; }
# The port that `CJ up` of the stored run waits on.
stored_port() { node -e 'console.log(new URL(JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).result.start.health).port)' "$S1/$1/run.json"; }
# $1 the tool, $2 the folder with its compose file
down() { [ -d "$2" ] && (cd "$2" && COMPOSE_PROJECT_NAME=cj6b$1 docker compose down -v --remove-orphans > /dev/null 2>&1); }
# $3 the name in the log file (default: the tool)
build() { (cd "$2" && COMPOSE_PROJECT_NAME=cj6b$1 docker compose build > "$S2/logs/build-${3:-$1}.txt" 2>&1); }

# One headless judge session. $1 the tool, $2 the label of the log, $3 the most it can cost in USD, $4 the prompt,
# $5 the port of the product (default: the port of run/<tool>.yaml).
session() {
  env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
    COMPOSE_PROJECT_NAME=cj6b$1 "$(pvar $1)=${5:-$(port $1)}" KUBECONFIG=/dev/null \
    RUN=$S2/logs REPO=$S2 PLUGIN=$M/plugins/code-judge BUDGET=$3 MODEL=claude-sonnet-5-5 EFFORT=medium \
    SETTINGS='{"outputStyle":"default"}' \
    bash $M/docs/spex/tools/spexrun.sh "$2" main "$4" > "$S2/logs/run-$2.txt" 2>&1
  echo "$(date '+%H:%M') judged $1: $(grep -m1 -o '[0-9.]* USD (cumulative)' "$S2/logs/run-$2.txt")"
}

# --- defects: the stored run with its copies of the code, in the work folder
# $1 the tool, $2 the name of its folders: the tool for `defects`, <tool>-b for `again`
prepare_defects() {
  local t=$1 n=${2:-$1}
  for d in clean blind docs-copy; do [ -d "$COPIES/$t/$d" ] || { echo "$t: no $COPIES/$t/$d" >&2; return 1; }; done
  mkdir -p "$WORK/$n" && cp -R "$S1/$t/." "$WORK/$n/" || return 1
  for d in clean blind docs-copy; do cp -cR "$COPIES/$t/$d" "$WORK/$n/" 2>/dev/null || cp -R "$COPIES/$t/$d" "$WORK/$n/" || return 1; done
  # The first scorecard must not stay: a scorecard in the work folder means that this run computed it.
  rm -f "$WORK/$n/scorecard.json" "$WORK/$n/scorecard.md"
}
# $1 the tool, $2 the name of its folders, $3 the scorecard of the check line's "before"
defects() {
  local t=$1 n=${2:-$1} before=${3:-}
  session "$t" "cjd-$n" 25 "/code-judge:defects --out $WORK/$n" "$(stored_port $t)"
  [ -f "$WORK/$n/scorecard.json" ] || { echo "   NO SCORECARD for $n, so nothing is copied to $S2/$n. Read $S2/logs/run-cjd-$n.txt, then: $0 remove $n"; return; }
  # The results go into the repo without the code and without pictures.
  rsync -a --delete --exclude clean --exclude blind --exclude docs-copy --exclude docs-run --exclude '*.png' "$WORK/$n/" "$S2/$n/"
  [ -n "$before" ] || before=$R2/$t/scorecard.json
  [ -f "$before" ] || before=$S1/$t/scorecard.json
  node -e '
    const [was, now] = process.argv.slice(1).map((f) => JSON.parse(require("fs").readFileSync(f, "utf8")));
    const rest = (c) => JSON.stringify([c.angles.works.lines.asked?.points, c.angles.works.lines.runs.points, c.angles.code.score, c.angles.tests.score]);
    const d = (c) => c.angles.works.lines.defects;
    if (now.partial.length) console.log(`   NOT COMPLETE: ${now.partial.join(", ")} did not run in full. The total is not final.`);
    console.log(`   Asked, Runs, Code and Tests are ${rest(was) === rest(now) ? "the same as before" : "NOT THE SAME AS BEFORE: look at it"}`);
    console.log(`   Defects line: ${d(was).points} -> ${d(now).points} of 25 · total: ${was.total} -> ${now.total}`);
    console.log(`   before: ${d(was).note.split(";")[0]}`);
    console.log(`   now:    ${d(now).note.split(";")[0]}`);
  ' "$before" "$S2/$n/scorecard.json"
}

# --- full: a whole second score, from the tag
build_full() {
  t=$1
  git -C "$SONG" rev-parse -q --verify "refs/tags/r6-$t" > /dev/null || { echo "no tag r6-$t: run docs/spex/tools/round6-freeze.sh first" >&2; return 1; }
  rm -rf "$SRC/$t" && mkdir -p "$SRC/$t" && git -C "$SONG" archive "r6-$t" | tar -x -C "$SRC/$t" || return 1
  build "$t" "$SRC/$t"
}
full() {
  session "$1" "$2" 40 "/code-judge:score --task $S1/songthrush-r6-first.yaml --result $S1/$1.yaml --out $S2/full-$1$3"
  [ -f "$S2/full-$1/scorecard.md" ] || echo "   NO SCORECARD for $1. Read $S2/logs/run-$2.txt, then: $0 resume $1"
}

mode=${1:-}
[ $# -ge 1 ] && shift
case "$mode" in
  defects)
    [ $# -ge 1 ] && [ $# -le 3 ] || { echo "usage: $0 defects <tool> [<tool> [<tool>]]   (at most three at a time)" >&2; exit 1; }
    for t in "$@"; do
      known "$t"
      [ ! -e "$WORK/$t" ] && [ ! -e "$S2/$t" ] || { echo "$t has a second run already, and nothing is changed. To run its defects part again, first: $0 remove $t" >&2; exit 1; }
    done
    echo "$(date '+%H:%M') copy and build"
    for t in "$@"; do
      prepare_defects "$t" && build "$t" "$WORK/$t/clean" && echo "$(date '+%H:%M') ready $t" || { echo "$(date '+%H:%M') NOT READY $t (see $S2/logs/build-$t.txt)"; exit 1; }
    done
    echo "$(date '+%H:%M') defects part: $*"
    first=1
    for t in "$@"; do
      [ $first = 1 ] || sleep 60
      first=0
      defects "$t" &
    done
    wait
    for t in "$@"; do down "$t" "$WORK/$t/clean"; done
    echo "$(date '+%H:%M') done. The results: $S2/<tool>/scorecard.md" ;;
  again)
    [ $# -ge 1 ] && [ $# -le 3 ] || { echo "usage: $0 again <tool> [<tool> [<tool>]]   (at most three at a time)" >&2; exit 1; }
    for t in "$@"; do
      known "$t"
      [ -f "$S2/$t/scorecard.json" ] || { echo "$t has no defects part in $S2/$t to compare with: run \`$0 defects $t\` first" >&2; exit 1; }
      [ ! -e "$WORK/$t-b" ] && [ ! -e "$S2/$t-b" ] || { echo "$t has a second defects part already, and nothing is changed. To run it again, first: $0 remove $t-b" >&2; exit 1; }
    done
    echo "$(date '+%H:%M') copy and build"
    for t in "$@"; do
      prepare_defects "$t" "$t-b" && build "$t" "$WORK/$t-b/clean" "$t-b" && echo "$(date '+%H:%M') ready $t-b" || { echo "$(date '+%H:%M') NOT READY $t-b (see $S2/logs/build-$t-b.txt)"; exit 1; }
    done
    echo "$(date '+%H:%M') second defects part: $*"
    first=1
    for t in "$@"; do
      [ $first = 1 ] || sleep 60
      first=0
      defects "$t" "$t-b" "$S2/$t/scorecard.json" &
    done
    wait
    for t in "$@"; do down "$t" "$WORK/$t-b/clean"; done
    echo "$(date '+%H:%M') done. \"before\" is the defects part in $S2/<tool>. The results: $S2/<tool>-b/scorecard.md" ;;
  full)
    [ $# -ge 1 ] && [ $# -le 3 ] || { echo "usage: $0 full <tool> [<tool> [<tool>]]   (at most three at a time)" >&2; exit 1; }
    for t in "$@"; do
      known "$t"
      [ ! -e "$S2/full-$t" ] || { echo "$S2/full-$t exists already. To finish a cut-off score: $0 resume $t. To judge again, move the folder away first." >&2; exit 1; }
    done
    echo "$(date '+%H:%M') build"
    for t in "$@"; do
      build_full "$t" && echo "$(date '+%H:%M') built $t" || { echo "$(date '+%H:%M') BUILD FAILED $t (see $S2/logs/build-$t.txt)"; exit 1; }
    done
    echo "$(date '+%H:%M') full score: $*"
    first=1
    for t in "$@"; do
      [ $first = 1 ] || sleep 60
      first=0
      full "$t" "cj-$t" "" &
    done
    wait
    for t in "$@"; do down "$t" "$SRC/$t"; done
    echo "$(date '+%H:%M') done" ;;
  resume)
    t=${1:?usage: $0 resume <tool>}
    known "$t"
    [ -d "$S2/full-$t/agents" ] || { echo "$t has no full score to resume in $S2/full-$t" >&2; exit 1; }
    down "$t" "$SRC/$t"
    full "$t" "cj-$t-resume" "

RESUME NOTE: this score was cut off in step 4. OUT is $S2/full-$t. Do NOT run step 1 (prepare) or step 2 (runs, ship): their results are in OUT. Start at step 3 (CJ up --out OUT). In step 4, an agent whose result file already exists in OUT/agents/ (judge-*.yaml, reviewer-*.yaml, docs-judge.yaml, breaker.yaml) is done: do not start it again. Start the testers (n=1 in wave 1, then n=2 in wave 2) and any other agent of the plan whose file is missing. Then follow steps 5 to 10 exactly as written."
    down "$t" "$SRC/$t" ;;
  remove)
    [ $# -ge 1 ] || { echo "usage: $0 remove <tool>|<tool>-b [...]" >&2; exit 1; }
    for t in "$@"; do known "${t%-b}"; done
    for t in "$@"; do
      if [ "$t" != "${t%-b}" ]; then
        # Only the result of `again`.
        down "${t%-b}" "$WORK/$t/clean"
        rm -rf "$WORK/$t" "$S2/$t"
        for f in build-$t.txt cjd-$t.json cjd-$t.err run-cjd-$t.txt; do rm -f "$S2/logs/$f"; done
        echo "removed the second defects part of ${t%-b}. Its first defects part in $S2/${t%-b} is as it was."
        continue
      fi
      down "$t" "$WORK/$t-b/clean"
      rm -rf "$WORK/$t-b" "$S2/$t-b"
      for f in build-$t-b.txt cjd-$t-b.json cjd-$t-b.err run-cjd-$t-b.txt; do rm -f "$S2/logs/$f"; done
      down "$t" "$WORK/$t/clean"
      down "$t" "$SRC/$t"
      rm -rf "$WORK/$t" "$S2/$t" "$S2/full-$t" "$SRC/$t"
      for f in build-$t.txt cjd-$t.json cjd-$t.err run-cjd-$t.txt cj-$t.json cj-$t.err run-cj-$t.txt cj-$t-resume.json cj-$t-resume.err run-cj-$t-resume.txt; do rm -f "$S2/logs/$f"; done
      echo "removed the second run of $t. The first score in $S1/$t and the recount in $R2/$t are as they were."
    done ;;
  *)
    echo "usage: $0 defects <tool>... | again <tool>... | full <tool>... | resume <tool> | remove <tool>|<tool>-b..." >&2
    exit 1 ;;
esac
