#!/bin/bash
cd /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/r3-B
exec env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET PORT=4102 COUNTRY=CZ CURRENCY=CZK LOCALE=cs-CZ TIME_ZONE=Europe/Prague DATA_DIR=./review-data "$@"
