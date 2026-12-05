N=cjrepro-backup
run() { echo "\$ $*"; docker exec -e BACKUPS=/tmp/b $N-runner sh -c "PATH=/scripts:\$PATH; $*" 2>&1; echo "[exit $?]"; }
sql() { echo "\$ psql $1: $2"; docker exec $N-$1 psql -U $1 -d $1 -tAc "$2" 2>&1; }
for d in identity school billing messages; do sql $d "create table t(v text); insert into t values('old, in the backup')"; done
run "backup.sh older"
for d in identity school billing; do sql $d "insert into t values('NEW work after the backup')"; done
# damage one data file of messages: overwrite the page header of table t
f=$(docker exec $N-messages psql -U messages -d messages -tAc "checkpoint" -c "select pg_relation_filepath('t')" | tail -1)
echo "damaging messages data file $f"
docker stop $N-messages >/dev/null
docker run --rm --volumes-from $N-messages postgres:17-alpine sh -c "printf '\377%.0s' \$(seq 64) | dd of=/var/lib/postgresql/data/$f conv=notrunc 2>/dev/null"
docker start $N-messages >/dev/null
for i in $(seq 60); do docker exec $N-messages pg_isready -h 127.0.0.1 -U messages >/dev/null 2>&1 && break; perl -e 'select(undef,undef,undef,0.5)'; done
for d in identity school billing; do sql $d "select v from t"; done
run "restore.sh older"
for d in identity school billing messages; do sql $d "select v from t"; done
run "ls -A /tmp/b"
