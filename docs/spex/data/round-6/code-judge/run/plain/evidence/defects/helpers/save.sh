#!/bin/bash
# Writes evidence/defects/<id>.txt: the command, its output and why it is wrong.
D=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/plain
B=$D/clean/backend
cd $D/evidence/defects/helpers
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/common:$B/identity:$B/school:$B/billing:$B/messages:$B/tests
UV="uv run --no-project --python 3.13 --with-requirements $B/requirements-dev.txt"
ENVLINE="cd $D/evidence/defects/helpers; PYTHONPATH=$B/{common,identity,school,billing,messages,tests}"
save() { # id why file args...
  id=$1; why=$2; shift 2
  { echo "\$ $ENVLINE"; echo "\$ uv run --no-project --python 3.13 --with-requirements $B/requirements-dev.txt $*"; echo
    $UV "$@" 2>&1; echo; echo "Why this is wrong: $why"; } > ../$id.txt
}
T="pytest -p no:cacheprovider -c /dev/null --rootdir . -q -s -W ignore"
save BAC-1 "a change of room only deleted the parent's in-time excuse and the make-up right that came with it." $T test_bac.py -k bac1
save BAC-2 "the parent's new application (status new, 5 days old, never handled) was deleted by the yearly purge without notice." $T test_bac.py -k bac2
save BAC-3 "the change was dated 2026-10-05, yet adding an unrelated March break moved the September lessons from Monday to Wednesday." $T test_bac.py -k bac3
save BAC-4 "the school pays back 5400 CZK for a child it charged only 4860 CZK." $T test_bac.py -k bac4
save BAC-5 "a finished term's enrolment got an end date after the term and its slot disappeared from that term's room statistics." $T test_bac.py -k bac5
docker run -d --rm --name cj-bac6-pg -e POSTGRES_PASSWORD=x -p 127.0.0.1:55477:5432 postgres:17 >/dev/null
for i in $(seq 30); do docker exec cj-bac6-pg pg_isready -h 127.0.0.1 >/dev/null && break; python3 -c 'import time; time.sleep(1)'; done
save BAC-6 "one child confirmed once for one group has two enrolments and is charged 2 x 2900 CZK." $T test_bac6.py
sed -i '' '1i\
$ docker run -d --rm --name cj-bac6-pg -e POSTGRES_PASSWORD=x -p 127.0.0.1:55477:5432 postgres:17
' ../BAC-6.txt
docker stop cj-bac6-pg >/dev/null
save BAC-7 "100 times the data (files kept and messages) costs more than 1000 times the time; at 10000 kept files, 1000 messages spend about 12 s inside one handler." python time_bac7.py
rm -rf outbox-tmp __pycache__
