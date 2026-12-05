"""C-1, the loop's half: a training run for the agent claude-code, with the
loop's own test fakes. The fake adjuster writes the brain in both layouts:
Codex's (AGENTS.md, .agents/skills/) and the one that the claude-code agent
record declares (CLAUDE.md, .claude/skills/). What does the loop upload?"""

import json
import tempfile
from pathlib import Path

from loopkit import HERE, TREE, change, make

from flywheel_loop import brain as brains

SKILL = "---\nname: cite-kb\ndescription: Use for tickets that need a KB citation.\n---\n\nCite the article id.\n"
WRITTEN = {
    "AGENTS.md": "Cite the articles. score: 0.8",
    ".agents/skills/cite-kb/SKILL.md": SKILL,
    "CLAUDE.md": "Cite the articles. score: 0.8",
    ".claude/skills/cite-kb/SKILL.md": SKILL,
}

record = json.loads((TREE / "deploy/flywheel-api/agents/claude-code.json").read_text())
print("agent record deploy/flywheel-api/agents/claude-code.json, brain:", json.dumps(record["brain"]))
print()

with tempfile.TemporaryDirectory(prefix="cj-C-1-") as tmp:
    step = {"files": WRITTEN, "change": change("no citations", "instructions: cite; new skill cite-kb")}
    training, api, mlflow, _ = make(Path(tmp), [step], iterations=1, patience=1, agent="claude-code", model="enmaas-glm-5-3")
    best = training.run()

print()
print("the plan's agent:", training.plan.agent)
v1 = mlflow.by_name("tr-1 v1")
v1_id = next(run_id for run_id, run in mlflow.runs.items() if run is v1)
print("the adjuster's task (adjuster/task.md), first sentence(s):")
print("  " + v1["files"]["adjuster/task.md"].split("\n")[0])
print()
print("files the adjuster wrote into brain/, and whether brain.is_brain_file takes them:")
for key in WRITTEN:
    print(f"  {key:40} {brains.is_brain_file(key)}")
print()
print("what the loop uploaded to MLflow under brain/ of brain v1's run:")
uploaded = {path: text for path, text in v1["files"].items() if path.startswith("brain/")}
for path in sorted(uploaded):
    print("  " + path)
print("what the loop uploaded as the best brain, under brain/ of the training's run:")
for path in sorted(p for p in mlflow.by_name("training tr-1")["files"] if p.startswith("brain/")):
    print("  " + path)
print()
print("the evaluations the loop started (split, agent, brain):")
for start in api.starts:
    print(f"  {start['split']:11} {start['agent']:12} {start['brain']}")
print()
print(f"best: brain v{best.number}, files {sorted(best.brain)}")
wanted = [record["brain"]["instructions_file"], record["brain"]["skills_folder"]]
print(f"is any uploaded brain file at the agent's own places {wanted}?",
      any(p[len("brain/"):].startswith(tuple(wanted)) for p in uploaded))

(HERE / "C-1.brain-from-loop.json").write_text(json.dumps({"run_id": v1_id, "files": uploaded}, indent=2))
