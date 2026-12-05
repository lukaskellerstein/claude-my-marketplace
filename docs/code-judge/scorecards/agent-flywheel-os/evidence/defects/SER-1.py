"""SER-1: the sample use case with a chain of YAML aliases in the input of one task file.

Each level runs in its own process, so its peak memory is its own.
    python SER-1.py 3 4 5 6 7        the levels to import with Registry.import_files
    python SER-1.py route 6          one level through POST /api/usecases/sample/imports
"""

import json
import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

UNIT = os.environ["UNIT"]
sys.path[:0] = [UNIT, os.path.join(UNIT, "tests")]
KEY = "tasks/pricing.yaml"
ANCHOR = b"  product: Console\n"


def chain(levels: int) -> bytes:
    names = "abcdefghijklmnop"
    lines = ["  a: &a [x, x, x, x, x, x, x, x, x, x]"]
    for i in range(1, levels):
        lines.append(f"  {names[i]}: &{names[i]} [" + ", ".join([f"*{names[i - 1]}"] * 10) + "]")
    return ("\n".join(lines) + "\n").encode()


def watchdog(levels: int, cap_mb: int) -> None:
    """Stop this process when its peak memory passes *cap_mb*, so the machine stays usable."""
    import threading

    start = time.perf_counter()

    def watch() -> None:
        while True:
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
            if peak > cap_mb:
                seconds = round(time.perf_counter() - start, 1)
                print(json.dumps({"levels": levels, "stopped_by_this_script": f"peak memory passed {cap_mb} MB after {seconds} s, the import had not ended"}), flush=True)
                os._exit(3)
            time.sleep(0.05)

    threading.Thread(target=watch, daemon=True).start()


def child(levels: int, mode: str) -> None:
    watchdog(levels, int(os.environ.get("CAP_MB", "6000")))
    from helpers import FIXTURE, tar_gz

    from flywheel_api.files import read_folder
    from flywheel_api.registry import Registry
    from flywheel_api.store import FileStore
    from flywheel_api.usecase import check

    files = read_folder(FIXTURE)
    assert ANCHOR in files[KEY]
    files[KEY] = files[KEY].replace(ANCHOR, ANCHOR + chain(levels))
    out = {"levels": levels, "task_file_bytes": len(files[KEY])}
    with tempfile.TemporaryDirectory() as tmp:
        registry = Registry(FileStore(Path(tmp) / "store"))
        if mode == "direct":
            start = time.perf_counter()
            check(files)
            checked = time.perf_counter()
            result = registry.import_files("sample", files, {"kind": "upload"})
            out |= {
                "check_s": round(checked - start, 3),
                "import_files_s": round(time.perf_counter() - checked, 3),
                "result": result.status,
            }
        else:
            from fastapi.testclient import TestClient

            from flywheel_api.app import create_app

            client = TestClient(create_app(registry))
            archive = tar_gz(files)
            start = time.perf_counter()
            response = client.post("/api/usecases/sample/imports", files={"file": ("s.tar.gz", archive, "application/gzip")})
            out |= {
                "upload_bytes": len(archive),
                "http_status": response.status_code,
                "request_s": round(time.perf_counter() - start, 3),
            }
    out["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 1)  # macOS counts bytes
    print(json.dumps(out), flush=True)


def main() -> None:
    args = sys.argv[1:]
    if args[0] == "child":
        return child(int(args[2]), args[1])
    mode = "direct"
    if args[0] == "route":
        mode, args = "route", args[1:]
    if mode == "direct":
        print("the task file with 3 levels:")
        print(chain(3).decode())
    for levels in args:
        done = subprocess.run(
            [sys.executable, "-B", __file__, "child", mode, levels], capture_output=True, text=True, timeout=540
        )
        print(done.stdout.strip() or f"levels {levels}: exit {done.returncode}: {done.stderr.strip()[-400:]}", flush=True)


main()
