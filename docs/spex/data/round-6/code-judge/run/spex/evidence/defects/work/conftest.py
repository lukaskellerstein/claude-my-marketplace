import importlib.util, sys
from pathlib import Path

TESTS = Path(__file__).resolve().parents[3] / "clean/backend/tests"
sys.path.insert(0, str(TESTS))
spec = importlib.util.spec_from_file_location("tree_conftest", TESTS / "conftest.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
sys.modules["tree_conftest"] = mod
world, later = mod.world, mod.later
