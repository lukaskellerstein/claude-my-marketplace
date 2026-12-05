"""Shared set-up: the tree's own test world (four services, in-memory bus), data in a temp folder."""
import sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
TREE = Path(__file__).resolve().parents[3] / "clean" / "backend"
sys.path[:0] = [str(TREE), str(TREE / "tests")]
from billed import Billed
from world import World
from common import clock

def school(moment="2026-08-18T09:00"):
    world = World(Path(tempfile.mkdtemp(prefix="repro-")))
    world.at(moment)
    return Billed(world).build()

def inv(s, family):
    return [(i["kind"], i["status"], i["number"], i["total"],
             [(l["kind"], l["amount"]) for l in i["lines"]]) for i in s.invoices(family)]
