"""SER-5: the store fails once on the put of usecase.json, the last put of an import; then the import is tried again.

The store is the project's FileStore in a temporary folder, wrapped so that one put raises.
"""

import os
import sys
import tempfile
import traceback
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]

from fastapi.testclient import TestClient  # noqa: E402
from helpers import FIXTURE, tar_gz  # noqa: E402

from flywheel_api.app import create_app  # noqa: E402
from flywheel_api.files import read_folder  # noqa: E402
from flywheel_api.registry import Registry  # noqa: E402
from flywheel_api.store import FileStore  # noqa: E402

SOURCE = {"kind": "upload"}


class FailsOnce(FileStore):
    """A FileStore whose next put of a usecase.json raises, as S3 or a killed pod would cut it."""

    armed = False

    def put(self, key: str, data: bytes) -> None:
        if self.armed and key.endswith("/usecase.json"):
            self.armed = False
            raise OSError(f"the bucket did not answer the put of {key}")
        super().put(key, data)


def attempt(label: str, call) -> None:
    try:
        result = call()
        print(f"  {label}: {result.status}, version {result.version['number']}")
    except Exception:  # noqa: BLE001
        print(f"  {label}: " + traceback.format_exc().strip().splitlines()[-1])


def upload(client: TestClient, files) -> str:
    response = client.post("/api/usecases/sample/imports", files={"file": ("s.tar.gz", tar_gz(files), "application/gzip")})
    return f"{response.status_code}  {response.text[:120]}"


def scenario(title: str, versions_before: int) -> None:
    print(f"\n{title}")
    with tempfile.TemporaryDirectory() as tmp:
        store = FailsOnce(Path(tmp) / "store")
        registry = Registry(store)
        files = read_folder(FIXTURE)
        for _ in range(versions_before):
            attempt("an import before the fault", lambda: registry.import_files("sample", dict(files), SOURCE))
            files["usecase.yaml"] = files["usecase.yaml"].replace(b"Product questions", b"Product questions, again")
        store.armed = True
        attempt("the import that is cut off", lambda: registry.import_files("sample", dict(files), SOURCE))
        print(f"  the store now fails no more. usecase.json: {store.get('usecases/sample/usecase.json') and 'names versions ' + str([v['number'] for v in __import__('json').loads(store.get('usecases/sample/usecase.json'))['versions']])}")
        number = versions_before + 1
        print(f"  usecases/sample/versions/{number}/version.json exists: {store.get(f'usecases/sample/versions/{number}/version.json') is not None}")
        attempt("the same files again", lambda: registry.import_files("sample", dict(files), SOURCE))
        changed = dict(files)
        changed["usecase.yaml"] = changed["usecase.yaml"].replace(b"Product questions", b"Other questions")
        attempt("changed files", lambda: registry.import_files("sample", changed, SOURCE))
        attempt("the same files, a third time", lambda: registry.import_files("sample", dict(files), SOURCE))
        client = TestClient(create_app(registry), raise_server_exceptions=False)
        print(f"  POST /api/usecases/sample/imports, the same files -> {upload(client, files)}")
        print(f"  POST /api/usecases/sample/imports, changed files  -> {upload(client, changed)}")
        print(f"  GET /api/usecases/sample -> {client.get('/api/usecases/sample').status_code}")
        print(f"  GET /api/usecases -> {client.get('/api/usecases').text[:100]}")


scenario("A. the first import of the name is cut off", 0)
scenario("B. the second version's import is cut off", 1)
