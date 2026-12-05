#!/bin/bash
# own throwaway network and databases; the running product is not touched
set -u
W="$(cd "$(dirname "$0")" && pwd)"; N=cjrepro-ops
SV="identity school billing messages"
cleanup() { for s in $SV; do docker rm -f -v $N-$s-db $N-$s-pg >/dev/null 2>&1; done; docker network rm $N >/dev/null 2>&1; }
trap cleanup EXIT
cleanup; docker network create $N >/dev/null
start() { docker run -d --name $N-$1 --network $N --network-alias $1 -e POSTGRES_USER=songthrush -e POSTGRES_PASSWORD=pw -e POSTGRES_DB=songthrush postgres:17-alpine >/dev/null; }
q() { docker exec $N-$1 psql -U songthrush -d songthrush -tA -v ON_ERROR_STOP=1 -c "$2" 2>&1; }
wait_db() { until docker exec $N-$1 pg_isready -h 127.0.0.1 -U songthrush >/dev/null 2>&1; do docker exec $N-$1 sleep 1; done; }
seed() { q $1 "CREATE TABLE event_outbox(id serial, created_at timestamptz default now(), sent_at timestamptz);
 CREATE TABLE marker(v text); INSERT INTO marker VALUES ('$2');
 CREATE TABLE bulk AS SELECT g, md5(g::text) m FROM generate_series(1,20000) g;" >/dev/null; }
state() { for s in $SV; do echo "  $s-$1: tables=$(q $s-$1 "select coalesce(string_agg(tablename,',' order by tablename),'(none)') from pg_tables where schemaname='public'") marker=$(q $s-$1 'select v from marker' | head -1)"; done; }
tool() { docker run --rm --network $N -e PGPASSWORD=pw -v "$W/backups:/backups" "${EXTRA[@]}" cj6superpowers2-backup:latest sh "$@" 2>&1; echo "  exit=$?"; }
EXTRA=(-e TZ=Europe/Prague)
rm -rf "$W/backups"/*

echo "=== OPS-1 ==="
for s in $SV; do start $s-db; done; for s in $SV; do wait_db $s-db; seed $s-db AT-BACKUP; done
echo '$ backup.sh once'; tool /scripts/backup.sh once
B=$(ls "$W/backups" | head -1)
for s in $SV; do q $s-db "UPDATE marker SET v='NEWER-than-backup'" >/dev/null; done
docker run --rm -v "$W/backups:/backups" cj6superpowers2-backup:latest sh -c "f=/backups/$B/school.dump; a=\$(stat -c %s \$f); truncate -s \$((a*6/10)) \$f; echo school.dump cut from \$a to \$(stat -c %s \$f) bytes; pg_restore --list \$f >/dev/null && echo 'pg_restore --list of the cut file: exit 0'"
echo "state before restore:"; state db
echo "\$ restore.sh $B"; tool /scripts/restore.sh "$B"
echo "state after restore:"; state db

echo "=== OPS-2 ==="
cleanup; docker network create $N >/dev/null; rm -rf "$W/backups"/*
for s in $SV; do start $s-pg; done; for s in $SV; do wait_db $s-pg; seed $s-pg REAL-server; done
EXTRA=(-e TZ=Europe/Prague)
for s in $SV; do U=$(echo $s | tr a-z A-Z); EXTRA+=(-e ${U}_DB_HOST=$s-pg); done
echo "env: ${EXTRA[*]}"
echo '$ backup.sh once'; tool /scripts/backup.sh once
B=$(ls "$W/backups" | head -1)
for s in $SV; do q $s-pg "UPDATE marker SET v='REAL-changed-after-backup'" >/dev/null; done
echo "--- case a: no server answers to <service>-db"
echo "\$ restore.sh $B"; tool /scripts/restore.sh "$B"
state pg
echo "--- case b: other servers answer to <service>-db"
for s in $SV; do start $s-db; done; for s in $SV; do wait_db $s-db; seed $s-db OTHER-server-own-data; done
echo "before:"; state db
echo "\$ restore.sh $B"; tool /scripts/restore.sh "$B"
echo "after, the configured servers:"; state pg
echo "after, the other servers:"; state db
