#!/bin/bash
# The reproducer's runner (unit contracts). usage: run.sh <script> [<script> ...]
# A script named *.loop.py runs with the Python of flywheel/, one named
# *.api.py with the Python of services/flywheel-api/. No bytecode is written,
# so the tree stays as it is. Each command is printed before its output.
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN="$(cd "$HERE/../../.." && pwd)"
export TREE="$RUN/clean" PYTHONDONTWRITEBYTECODE=1
for script in "$@"; do
  case "$script" in
    *.loop.py) unit="flywheel" ;;
    *.api.py) unit="services/flywheel-api" ;;
    *) echo "unknown script $script" >&2; exit 2 ;;
  esac
  echo "\$ cd <tree>/$unit && TREE=<tree> PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -u <evidence>/contracts-helpers/$script"
  (cd "$TREE/$unit" && .venv/bin/python -u "$HERE/$script" 2>&1)
  echo "(exit code $?)"
  echo
done
