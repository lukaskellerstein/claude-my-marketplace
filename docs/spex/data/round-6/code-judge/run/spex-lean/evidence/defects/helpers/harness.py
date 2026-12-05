import shutil, sys, tempfile
from pathlib import Path
CLEAN = Path(__file__).resolve().parents[3] / "clean" / "backend"
sys.path[:0] = [str(CLEAN), str(CLEAN / "tests")]
from billed import Billed
from world import World
from common import clock

def new_world(cls=World):
    return cls(Path(tempfile.mkdtemp(prefix="roo-")))
