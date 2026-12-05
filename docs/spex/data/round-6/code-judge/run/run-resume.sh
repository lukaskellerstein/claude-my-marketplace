#!/bin/bash
# Finish a Code Judge score that was cut off after its wave 1 judges: run-resume.sh <tool>.
# Steps 1 and 2 (prepare, runs, ship) are done, and the files in agents/ stay. Same settings as run-all.sh.
S=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run
M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
W=$HOME/Projects/Github/lukaskellerstein/spex-songthrush/.worktrees
port() { case $1 in plain) echo 4711 ;; spex) echo 4712 ;; speckit) echo ${SPECKIT_PORT:-4713} ;; bmad) echo 4714 ;; superpowers) echo 4715 ;; esac; }
pvar() { [ "$1" = bmad ] && echo GATEWAY_PORT || echo SONGTHRUSH_PORT; }
t=$1
(cd $W/$t && COMPOSE_PROJECT_NAME=cj6$t docker compose down -v --remove-orphans > /dev/null 2>&1)
env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
  COMPOSE_PROJECT_NAME=cj6$t "$(pvar $t)=$(port $t)" KUBECONFIG=/dev/null \
  RUN=$S/logs REPO=$S PLUGIN=$M/plugins/code-judge BUDGET=40 MODEL=claude-sonnet-5-5 EFFORT=medium \
  SETTINGS='{"outputStyle":"default"}' \
  bash $M/docs/spex/tools/spexrun.sh cj-$t-resume main \
  "/code-judge:score --task $S/songthrush-r6-first.yaml --result $S/$t.yaml --out $S/$t

RESUME NOTE: this score was cut off in step 4. OUT is $S/$t. Do NOT run step 1 (prepare) or step 2 (runs, ship): their results are in OUT. Start at step 3 (CJ up --out OUT). In step 4, an agent whose result file already exists in OUT/agents/ (judge-*.yaml, reviewer-*.yaml, docs-judge.yaml, breaker.yaml) is done: do not start it again. Start the testers (n=1 in wave 1, then n=2 in wave 2) and any other agent of the plan whose file is missing. Then follow steps 5 to 9 exactly as written." > $S/logs/run-$t-resume.txt 2>&1
echo "$(date '+%H:%M') judged $t: $(grep -m1 -o '[0-9.]* USD (cumulative)' $S/logs/run-$t-resume.txt)"
