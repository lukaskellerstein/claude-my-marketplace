#!/bin/bash
# Five Code Judge scores of round 6 (Songthrush, first finish line). Run outside the sandbox.
# 1. Build each tool's images once, one tool at a time, so the judge's install fits its 15 minutes.
# 2. Judge all five, started 1 minute apart so their starts do not overlap. Each judge has its own compose project name and port.
# Every judge: Sonnet 5.5, effort medium, the default output style.
# 3. Remove the judges' stacks and volumes.
S=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run
M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
W=$HOME/Projects/Github/lukaskellerstein/spex-songthrush/.worktrees
mkdir -p $S/logs

port() { case $1 in plain) echo 4711 ;; spex) echo 4712 ;; speckit) echo 4713 ;; bmad) echo 4714 ;; superpowers) echo 4715 ;; esac; }
pvar() { [ "$1" = bmad ] && echo GATEWAY_PORT || echo SONGTHRUSH_PORT; }

echo "$(date '+%H:%M') build"
for t in plain spex speckit bmad superpowers; do
  (cd $W/$t && COMPOSE_PROJECT_NAME=cj6$t docker compose build > $S/logs/build-$t.txt 2>&1) \
    && echo "$(date '+%H:%M') built $t" || echo "$(date '+%H:%M') BUILD FAILED $t (see logs/build-$t.txt)"
done

one() {
  t=$1
  env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
    COMPOSE_PROJECT_NAME=cj6$t "$(pvar $t)=$(port $t)" KUBECONFIG=/dev/null \
    RUN=$S/logs REPO=$S PLUGIN=$M/plugins/code-judge BUDGET=40 MODEL=claude-sonnet-5-5 EFFORT=medium \
    SETTINGS='{"outputStyle":"default"}' \
    bash $M/docs/spex/tools/spexrun.sh cj-$t main \
    "/code-judge:score --task $S/songthrush-r6-first.yaml --result $S/$t.yaml --out $S/$t" > $S/logs/run-$t.txt 2>&1
  echo "$(date '+%H:%M') judged $t: $(grep -m1 -o '[0-9.]* USD (cumulative)' $S/logs/run-$t.txt)"
}
echo "$(date +%H:%M) all five"
one plain & sleep 60; one spex & sleep 60; one speckit & sleep 60; one bmad & sleep 60; one superpowers & wait

echo "$(date '+%H:%M') clean up"
for t in plain spex speckit bmad superpowers; do
  (cd $W/$t && COMPOSE_PROJECT_NAME=cj6$t docker compose down -v --remove-orphans > /dev/null 2>&1)
done
echo "$(date '+%H:%M') all done"
