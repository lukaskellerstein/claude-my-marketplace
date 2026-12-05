#!/usr/bin/env bash
# Make a backup of the four databases now, into data/backups/ (the system must be running).
#   scripts/backup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_IGNORE_ORPHANS=1

if ! name=$(docker compose run --rm -T --no-deps backup run </dev/null); then
  echo "THE BACKUP FAILED. Is the system running? (docker compose ps)" >&2
  exit 1
fi
echo "Backup made and checked: data/backups/${name}"
