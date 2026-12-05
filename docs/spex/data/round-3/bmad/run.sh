#!/bin/bash
# wrapper: driver without payment/mail env vars
export RUN=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r3/bmad
exec env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET bash /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/spexrun.sh "$@"
