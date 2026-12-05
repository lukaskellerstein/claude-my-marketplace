#!/bin/bash
# Six Code Judge scores of round 5, three at a time. Run outside the sandbox.
S=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r5/cj
M=$HOME/Projects/Github/lukaskellerstein/claude-my-marketplace
W=$HOME/Projects/Github/lukaskellerstein/spex-ecommerce/.worktrees
one() {
  t=$1; path=$2
  env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY \
    RUN=$S/logs REPO=$S PLUGIN=$M/plugins/code-judge BUDGET=35 \
    bash $M/docs/spex/tools/spexrun.sh cj-$t main \
    "/code-judge:score ${path}--task $S/kettlebird-r5.yaml --result $S/$t.yaml --out $S/$t" > $S/logs/run-$t.txt 2>&1
  echo "$(date '+%H:%M') done $t"
}
echo "$(date '+%H:%M') wave 1"
one plain "" & one beads "$W/beads " & one superpowers "" & wait
echo "$(date '+%H:%M') wave 2"
one spex4 "" & one speckit "$W/speckit " & one bmad "" & wait
echo "$(date '+%H:%M') all done"
