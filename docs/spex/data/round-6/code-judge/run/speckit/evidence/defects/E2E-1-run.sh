#!/bin/sh
# Runs lines 42-45 of e2e/restore/test_sample_data.sh unchanged (taken with sed) against a
# private school container that is paused and never resumed. "docker compose exec -T school"
# is redirected to that container; expect/fail come from the tree's lib.sh text.
set -eu
TREE="$1"; C=cjrepro-e2e1-school
eval "$(sed -n '/^fail()/p;/^expect()/p' "$TREE/e2e/restore/lib.sh")"
docker() { if [ "$1 $2 $3 $4" = "compose exec -T school" ]; then shift 4; command docker exec "$C" "$@"; else command docker "$@"; fi; }
in_c() { command docker exec "$C" python -c "$1"; }
until in_c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health')" 2>/dev/null; do :; done
echo "pause: $(in_c "import urllib.request as u; print(u.urlopen(u.Request('http://127.0.0.1:8000/internal/pause', method='POST')).read().decode())")"
echo "--- what the school really answers (resume never called):"
in_c "
import urllib.request as u, urllib.error as e
try: u.urlopen(u.Request('http://127.0.0.1:8000/public/applications', data=b'{}', method='POST', headers={'X-Requested-With': 't', 'Content-Type': 'application/json'}))
except e.HTTPError as x: print(x.code, x.read().decode())
"
echo "--- the script's own assertion, lines 42-46:"
eval "$(sed -n '42,46p' "$TREE/e2e/restore/test_sample_data.sh")"
