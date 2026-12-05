set -u
R=/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/spex
E=$R/evidence/defects; mkdir -p $E
cp "$0" $E/backup-setup.sh
N=cjrepro-backup
docker network create $N >/dev/null
for d in identity school billing messages; do
  docker run -d --name $N-$d --network $N --network-alias $d-db -e POSTGRES_USER=$d -e POSTGRES_PASSWORD=$d -e POSTGRES_DB=$d postgres:17-alpine >/dev/null
done
docker run -d --name $N-runner --network $N -v $R/clean/backup:/scripts:ro postgres:17-alpine sleep 3600 >/dev/null
for d in identity school billing messages; do
  for i in $(seq 60); do docker exec $N-$d pg_isready -h 127.0.0.1 -U $d >/dev/null 2>&1 && break; perl -e 'select(undef,undef,undef,0.5)'; done
done
