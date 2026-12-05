#!/bin/sh
# needs: docker compose -p cj6speckit-repro-test -f compose.test.yaml up -d (TEST_PG_PORT=56499 TEST_NATS_PORT=56299)
# and a venv: UV_PROJECT_ENVIRONMENT=<evidence>/helpers/venv uv sync --all-packages --frozen
# usage: run.sh <service> <pytest args...>   (own throw-away postgres: compose.test.yaml, port 56499)
s=$1; shift
cd /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/clean/services/$s
TEST_PG_PORT=56499 TEST_NATS_PORT=56299 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../../libs/common:/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/evidence/helpers/$s /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/evidence/helpers/venv/bin/python -B -m pytest -p no:cacheprovider -c pyproject.toml --rootdir=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/evidence/helpers/$s --confcutdir=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/evidence/helpers/$s -s -q --tb=short "$@" 2>&1 | grep -v ' INFO '
