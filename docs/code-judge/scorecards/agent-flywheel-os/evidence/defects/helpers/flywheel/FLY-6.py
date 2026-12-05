"""FLY-6: PATIENCE=0 stops the run after step 1, even when its brain was kept."""

import tempfile
from pathlib import Path

import fly_common
from flywheel_loop.__main__ import plan_from

EDITS = [
    {"files": {"AGENTS.md": "Cite the articles. score: 0.8"}, "change": fly_common.change("no citations", "AGENTS.md: cite")},
    {"files": {"AGENTS.md": "Cite and name the command. score: 0.9"}, "change": fly_common.change("no command", "AGENTS.md: command")},
    {"files": {"AGENTS.md": "Cite, command, be brief. score: 0.95"}, "change": fly_common.change("too long", "AGENTS.md: brief")},
]

plan = plan_from({"USECASE": "support", "TRAINING_ID": "tr-1", "PATIENCE": "0", "ITERATIONS": "3"})
print(f"plan_from(env with PATIENCE=0, ITERATIONS=3) accepts it: patience={plan.patience} iterations={plan.iterations}\n")

for patience in (0, 1):
    with tempfile.TemporaryDirectory(prefix="fly6-") as tmp:
        script = fly_common.fake_opencode(Path(tmp), *EDITS)
        training, api, mlflow = fly_common.make_training(script, iterations=3, patience=patience)
        print(f"== Plan(patience={patience}, iterations=3); each of the 3 planned edits brings a better brain")
        best = training.run()
        print(f"brains scored: {[(f'v{it.number}', it.train, it.decision) for it in training.iterations]}")
        print(f"stop_reason tag of the training's run: {mlflow.by_name('training tr-1')['tags']['stop_reason']!r}")
        print(f"adjust steps that never ran (edits the adjuster was never asked for): {fly_common.edits_left()}")
        print(f"best brain: v{best.number}, train {best.train}\n")
