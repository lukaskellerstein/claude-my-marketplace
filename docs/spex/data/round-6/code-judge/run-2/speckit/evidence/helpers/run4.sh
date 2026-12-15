#!/bin/sh
cd /Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/speckit/clean/services/school
TEST_PG_PORT=56498 TEST_NATS_PORT=56298 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../../libs/common /Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/speckit/evidence/helpers/venv/bin/python -B -m pytest -p no:cacheprovider -c pyproject.toml --rootdir=/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/speckit/clean/services/school -s -q --tb=short "$@" 2>&1 | grep -v ' INFO '
