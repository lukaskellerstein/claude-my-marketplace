#!/bin/sh
cd /Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/clean/services/school
H=/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/evidence/helper5
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. TEST_PG_PORT=56532 TEST_NATS_PORT=56322 ../../.venv/bin/python -m pytest -p no:cacheprovider -s -q --rootdir=$H -c /dev/null $H/$1 2>&1 | grep -v Warning | tail -${2:-25}
