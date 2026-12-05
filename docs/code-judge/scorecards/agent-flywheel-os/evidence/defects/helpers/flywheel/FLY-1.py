"""FLY-1: a colon in a skill's description replaces it with a generic one."""

import contextlib
import io
import tempfile
from pathlib import Path

import fly_common  # noqa: F401  sets sys.path
import conftest
import yaml
from flywheel_loop import brain as brains
from flywheel_loop.adjust import Words, take_adjusted

KEY = ".agents/skills/billing/SKILL.md"
HEAD = "name: billing\ndescription: Use when the ticket is about billing: refunds or invoices.\n"
TEXT = f"---\n{HEAD}---\n\nRefund within 14 days.\n"
TEXT_MORE = f"---\n{HEAD}license: MIT\nallowed-tools: Read\n---\n\nRefund within 14 days.\n"
TEXT_QUOTED = TEXT.replace("Use when the ticket is about billing: refunds or invoices.", '"Use when the ticket is about billing: refunds or invoices."')


def show(title: str, text: str) -> None:
    print(f"--- {title}")
    print(text, end="" if text.endswith("\n") else "\n")
    print("--- end")


print("1. YAML refuses the adjuster's frontmatter:")
try:
    yaml.safe_load(HEAD)
except yaml.YAMLError as exc:
    print(f"   {type(exc).__name__}: {' '.join(str(exc).split())}")

print("\n2. repair_skill(key, text, 'ticket') on the text of the finding")
show("the adjuster wrote", TEXT)
out = io.StringIO()
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
    repaired = brains.repair_skill(KEY, TEXT, "ticket")
show("repair_skill returned", repaired)
print(f"   printed by repair_skill: {out.getvalue()!r}")

print("\n3. the same, with two more frontmatter fields")
show("the adjuster wrote", TEXT_MORE)
show("repair_skill returned", brains.repair_skill(KEY, TEXT_MORE, "ticket"))

print("\n4. take_adjusted on a brain folder that holds the adjuster's new skill")
with tempfile.TemporaryDirectory(prefix="fly1-") as tmp:
    folder = Path(tmp) / "brain"
    brains.write({KEY: TEXT}, folder)
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        updates = take_adjusted(folder, {}, Words.of(conftest.DEFINITION))
    show(f"take_adjusted gave updates[{KEY!r}]", updates[KEY])
    print(f"   printed by take_adjusted: {out.getvalue()!r}")

print("\n5. control: the same description in quotes is kept as the adjuster wrote it")
print(f"   unchanged: {brains.repair_skill(KEY, TEXT_QUOTED, 'ticket') == TEXT_QUOTED}")

wrote = "Use when the ticket is about billing: refunds or invoices."
got = yaml.safe_load(repaired.split("---\n")[1])["description"]
print(f"\nRESULT: description written {wrote!r}, description scored {got!r}, lost: {got != wrote}")
