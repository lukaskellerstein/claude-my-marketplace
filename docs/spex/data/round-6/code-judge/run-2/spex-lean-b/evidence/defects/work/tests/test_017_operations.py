import os
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SERVICES = ["identity", "school", "billing", "messages"]


def fake(folder: Path, name: str, script: str) -> None:
    path = folder / name
    path.write_text(f"#!/bin/sh\n{script}\n")
    path.chmod(0o755)


def run(command, tmp_path, answer="", cwd=ROOT):
    env = {"PATH": f"{tmp_path / 'bin'}:{os.environ['PATH']}",
           "BACKUP_DIR": str(tmp_path / "copies")}
    return subprocess.run(command, env=env, cwd=cwd, input=answer, text=True,
                          capture_output=True, timeout=30)


def test_017_a1_the_nightly_copy_of_four_databases_keeps_30_days(tmp_path):
    (tmp_path / "bin").mkdir()
    # Writes the file named after -f.
    fake(tmp_path / "bin", "pg_dump",
         'while [ $# -gt 0 ]; do [ "$1" = -f ] && echo copy > "$2"; shift; done')
    copies = tmp_path / "copies"
    old, kept = (str(date.today() - timedelta(days=n)) for n in (31, 30))
    for name in (old, kept):
        (copies / name).mkdir(parents=True)
    script = ["sh", str(ROOT / "backup/backup.sh"), "once"]
    assert run(script, tmp_path).returncode == 0
    today = copies / str(date.today())
    assert sorted(p.name for p in today.iterdir()) == sorted(f"{s}.dump" for s in SERVICES)
    assert (copies / kept).exists() and not (copies / old).exists()
    # A failing night removes nothing.
    (copies / old).mkdir()
    fake(tmp_path / "bin", "pg_dump", "exit 1")
    assert run([*script, "again"], tmp_path).returncode != 0
    assert (copies / old).exists() and not (copies / "again").exists()
    assert (today / "school.dump").exists()
    compose = (ROOT / "compose.yaml").read_text()
    assert '"/backup/backup.sh", "loop"' in compose and "./backups:/backups" in compose


def test_017_a2_restore_asks_first_and_restores_all_four(tmp_path):
    """The restore itself runs on PostgreSQL; here: what the one command does."""
    work = tmp_path / "work"
    (work / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts/restore.sh", work / "scripts")
    night = work / "backups" / "2026-12-03"
    night.mkdir(parents=True)
    (tmp_path / "bin").mkdir()
    log = tmp_path / "docker.log"
    fake(tmp_path / "bin", "docker", f'echo "$@" >> {log}')
    command = ["bash", str(work / "scripts/restore.sh"), "2026-12-03"]
    assert run(command, tmp_path, "yes\n").returncode == 1  # copy not complete
    for service in SERVICES:
        (night / f"{service}.dump").write_text("x")
    assert run(command, tmp_path, "no\n").returncode == 1
    assert not log.exists()
    assert run(command, tmp_path, "yes\n").returncode == 0
    steps = log.read_text().splitlines()
    assert steps[0].startswith("compose stop") and "before-restore" in steps[1]
    assert steps[2].endswith("restore 2026-12-03")


@pytest.mark.skipif(not shutil.which("kubectl"), reason="kubectl is not installed")
def test_017_a3_kubernetes_files_build_for_every_part():
    built = subprocess.run(["kubectl", "kustomize", str(ROOT)], capture_output=True, text=True,
                           timeout=60, check=True).stdout
    documents = built.split("\n---\n")

    def names(kind):
        return {d.split("  name: ")[1].split("\n")[0] for d in documents if f"\nkind: {kind}\n"
                in f"\n{d}"}

    parts = {"web", "gateway", *SERVICES}
    assert names("Deployment") == parts
    assert names("StatefulSet") == {"nats", *(f"{s}-db" for s in SERVICES)}
    assert names("CronJob") == {"backup"}
    assert parts <= names("Service")


def test_017_a4_the_readme_explains_what_the_office_needs():
    readme = (ROOT / "README.md").read_text()
    for part in ("docker compose up", "create-director", "sample-data.sh", "## The office's work",
                 "## Backups", "restore.sh", "## Replace before real use"):
        assert part in readme
