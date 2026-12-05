#!/bin/bash
# wrapper: OpenSpec CLI from $S/tools on PATH, no global config, no telemetry
export RUN=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/openspec
export PATH=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/tools/openspec/node_modules/.bin:$PATH
export XDG_CONFIG_HOME=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/tools/openspec-xdg OPENSPEC_TELEMETRY=0 OPENSPEC_NO_AUTO_CONFIG=1 OPENSPEC_NO_COMPLETIONS=1 OPENSPEC_NO_UPDATE_CHECK=1
exec /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/spexrun.sh "$@"
