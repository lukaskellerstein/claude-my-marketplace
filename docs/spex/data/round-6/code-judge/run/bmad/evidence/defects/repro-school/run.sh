# usage: run.sh <test name> <N>
E="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --name cjrepro-svcschool-t-$1-$2 --network cjrepro-svcschool -e N=$2 \
  -e TEST_DATABASE_URL=postgresql+psycopg://test:test@cjrepro-svcschool-pg:5432/postgres \
  -e TEST_NATS_URL=nats://nowhere:4222 \
  -v "$E/test_zz_repro.py:/srv/tests/test_zz_repro.py:ro" cj6bmad-test-school \
  python -m pytest -q -s -p no:cacheprovider tests/test_zz_repro.py -k $1 --log-level=CRITICAL
