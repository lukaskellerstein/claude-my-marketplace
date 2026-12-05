"""FLY-4: an empty line before a skill's frontmatter gives it a second, generic one."""

import fly_common  # noqa: F401  sets sys.path
import yaml
from flywheel_loop import brain as brains

KEY = ".agents/skills/sev1/SKILL.md"
GOOD = "---\nname: sev1\ndescription: Use when production is down.\n---\n\nPage on-call.\n"
TEXT = "\n" + GOOD

print(f"the adjuster wrote (repr): {TEXT!r}")
result = brains.repair_skill(KEY, TEXT, "ticket")
print(f"repair_skill returned (repr): {result!r}")
print("--- repair_skill returned")
print(result, end="")
print("--- end")

first_block = result.split("---\n")[1]
print(f"\nthe frontmatter an agent reads (the first block): {yaml.safe_load(first_block)}")
print(f"the adjuster's own block is now body text: {'description: Use when production is down.' in result.split('---\n', 2)[2]}")
print(f"control, the same text without the empty first line is returned unchanged: {brains.repair_skill(KEY, GOOD, 'ticket') == GOOD}")
got = yaml.safe_load(first_block)["description"]
print(f"\nRESULT: description written 'Use when production is down.', description the agent reads {got!r}")
