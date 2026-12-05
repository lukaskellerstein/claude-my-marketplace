#!/bin/bash
# One Code Judge score of round 6, for a judge that must run again: run-one.sh <tool>. Same settings as run-all.sh.
S=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run
M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
W=$HOME/Projects/Github/lukaskellerstein/spex-songthrush/.worktrees
mkdir -p $S/logs

port() { case $1 in plain) echo 4711 ;; spex) echo 4712 ;; speckit) echo 4713 ;; bmad) echo 4714 ;; superpowers) echo 4715 ;; spex-lean) echo 4716 ;; esac; }
pvar() { case $1 in bmad) echo GATEWAY_PORT ;; spex-lean) echo WEB_PORT ;; *) echo SONGTHRUSH_PORT ;; esac; }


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
one "$1"
