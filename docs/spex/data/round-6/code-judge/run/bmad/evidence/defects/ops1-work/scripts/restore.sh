#!/usr/bin/env bash
# Put all four databases back to a backup (the current state is saved first).
#   scripts/restore.sh                   list the backups
#   scripts/restore.sh <name>            restore; asks you to type "yes"
#     --yes              do not ask
#     --without-saving   only when a database is too damaged to be saved first
set -euo pipefail
cd "$(dirname "$0")/.."
export COMPOSE_IGNORE_ORPHANS=1

usage() {
  echo "usage: scripts/restore.sh [<backup name> [--yes] [--without-saving]]" >&2
  exit 2
}

compose() { docker compose "$@"; }
# The backup tool in a container of its own; it needs nothing else to be started.
tool() { compose run --rm -T --no-deps backup "$@" </dev/null; }
say() { printf '\n== %s\n' "$*"; }
# Written by the tool before the first swap, removed when the restore is complete. While
# it is there no service is started.
marker=data/backups/.unfinished-restore

name=""
yes=0
save=1
for argument in "$@"; do
  case "$argument" in
    --yes) yes=1 ;;
    --without-saving) save=0 ;;
    -*) usage ;;
    *)
      [[ -z $name ]] || usage
      name=${argument%/}
      name=${name##*/} # data/backups/<name> is accepted too
      ;;
  esac
done

if [[ -z $name ]]; then
  [[ $# -eq 0 ]] || usage
  tool list
  echo
  echo "To restore one: scripts/restore.sh <name>"
  exit 0
fi

# Two restores at once would swap each other's databases: one holds this directory, with
# its process id, until it ends. A lock whose process is gone is taken over.
lock=.restore.lock
running() { [[ -n $1 ]] && { kill -0 "$1" 2>/dev/null || ps -p "$1" >/dev/null 2>&1; }; }
holder() { cat "$lock/pid" 2>/dev/null || true; }
refused() {
  echo "Another restore is running${1:+ (process $1)}. Nothing was changed." >&2
  echo "If none is, remove the directories ${lock}* and try again." >&2
  exit 1
}
if ! mkdir "$lock" 2>/dev/null; then
  other=$(holder)
  # Just made: its id is a moment away.
  if [[ -z $other ]]; then
    sleep 1
    other=$(holder)
  fi
  if running "$other"; then refused "$other"; fi
  # One at a time may take a dead lock over.
  mkdir "$lock.takeover" 2>/dev/null || refused ""
  other=$(holder)
  if running "$other"; then
    rmdir "$lock.takeover"
    refused "$other"
  fi
  rm -rf "$lock"
  mkdir "$lock" 2>/dev/null || { rmdir "$lock.takeover"; refused ""; }
  echo $$ >"$lock/pid"
  rmdir "$lock.takeover"
else
  echo $$ >"$lock/pid"
fi
release() { rm -rf "$lock"; }
trap release EXIT
trap 'exit 130' INT TERM

# An earlier restore that ended half way, and the backup it saved first.
rerun=0
earlier=""
if [[ -e $marker ]]; then
  rerun=1
  earlier=$(cat "$marker")
fi
left_stopped() {
  echo "An earlier restore did not finish: the databases may hold a mix or be incomplete." >&2
  echo "The services are left stopped; do not start them." >&2
  echo "Run the restore again: scripts/restore.sh ${name}" >&2
}
# What the saved backup holds.
saved_note() {
  if ((!rerun)); then
    echo "The state from before this restore is saved: data/backups/${saved}"
    return 0
  fi
  echo "data/backups/${saved} holds the HALF-RESTORED state."
  if [[ -n $earlier ]]; then
    echo "The state from before the first attempt is data/backups/${earlier}"
  else
    echo "The first attempt saved no backup of the state before it."
  fi
}

# 1. Nothing is touched before the backup has been read back completely.
say "Checking backup ${name}"
if ! tool verify "$name"; then
  echo "Nothing was changed." >&2
  if ((rerun)); then left_stopped; fi
  exit 1
fi

if ((!yes)); then
  echo
  echo "Everything entered after this backup will be gone from the system."
  printf 'Type yes to restore: '
  answer=""
  read -r answer || true
  if [[ $answer != yes ]]; then
    echo "Nothing was changed."
    if ((rerun)); then left_stopped; fi
    exit 1
  fi
fi

# From here on, say what state the system is in if something goes wrong.
stage=stopped
saved=""
finished() {
  status=$?
  trap - EXIT
  set +e # whatever fails while reporting, the lock is released
  if [[ $status -eq 0 ]]; then
    release
    exit 0
  fi
  echo >&2
  echo "THE RESTORE DID NOT FINISH." >&2
  case $stage in
    stopped)
      if [[ -e $marker ]]; then
        left_stopped
      else
        echo "The databases are unchanged. Starting the system again..." >&2
        compose up -d --wait >&2 || echo "It did not start: run docker compose up -d --wait" >&2
      fi
      ;;
    swapping)
      echo "The databases may have been changed in part. The services are left stopped;" >&2
      echo "do not start them. Run this again: scripts/restore.sh ${name}" >&2
      ;;
    swapped)
      echo "The databases now hold the backup ${name}, but the restore is not complete" >&2
      echo "(old events or erased families may remain). The services are left stopped;" >&2
      echo "do not start them. Run this again: scripts/restore.sh ${name}" >&2
      ;;
    starting)
      echo "The restore itself is done, but not everything started. See: docker compose ps" >&2
      echo "and docker compose logs; then run: docker compose up -d --wait" >&2
      ;;
  esac
  if [[ -n $saved ]]; then
    saved_note >&2
  fi
  release
  exit "$status"
}
trap finished EXIT

# 2. Stop everything that reads or writes. The databases and NATS stay.
say "Stopping the system"
compose stop gateway web identity school billing messages backup
compose up -d --wait identity-db school-db billing-db messages-db nats

# 3. Save what is there now, and note which families have been erased.
tool recover
if ((save)); then
  say "Saving the current state"
  saved=$(tool run --before-restore)
  saved_note
else
  say "NOT saving the current state (--without-saving)"
  tool erased-ids
fi

# 4. Load every dump beside the live databases, then swap them in together.
say "Restoring the four databases"
stage=swapping
result=0
tool restore-databases "$name" --saved "$saved" || result=$?
if ((result != 0)); then
  # 1: refused before anything, 3: a load or swap failed and was undone.
  if ((result == 1 || result == 3)); then stage=stopped; fi
  exit "$result"
fi
stage=swapped

# 5. The stream holds events of the replaced state: it goes. Services publish theirs again.
say "Clearing the event stream"
compose run --rm -T --no-deps school python -m app.cli delete-stream </dev/null

# 6. A family erased after the backup was made is erased again.
say "Erasing again the families erased since then"
erased=$(tool erased-list)
if [[ -n $erased ]]; then
  printf '%s\n' "$erased" | compose run --rm -T --no-deps school python -m app.cli erase-listed
else
  echo "No family has been erased."
fi
# The restored books may lack payments made since: nobody is reminded or blocked until
# the office has loaded a bank statement (or says so).
say "Holding reminders and blocks"
compose run --rm -T --no-deps billing python -m app.cli hold-reminders </dev/null
tool restore-finished

# 7. Everything up again.
say "Starting the system"
stage=starting
compose up -d --wait

cat <<TEXT

Restored: ${name}
${saved:+$(saved_note)
}
What a restore cannot undo - please check now:
 * Everything entered after the backup is gone: applications, marks, invoices, payments.
 * Invoices issued after the backup are gone and their numbers will be used again.
   Look in data/outbox/email/ for invoices that were already sent.
 * Payments made after the backup are missing. So that nobody is reminded or blocked from
   booking make-ups for them, reminders and new blocks are ON HOLD: load the latest bank
   statement on the Banka screen (that lifts the hold; assign unmatched payments), or lift
   it there by hand. Card payments made after the backup are not in a statement of their
   own: check those with the card provider.
 * Messages that were sent stay sent; ones still waiting at the time of the backup go again.
 * Files of messages sent after the backup stay in data/outbox/, and erasing that family
   later does not remove them: delete them by hand.
 * Accounts blocked and passwords changed since the backup are as they were before.
 * Everyone has to sign in again.
TEXT
