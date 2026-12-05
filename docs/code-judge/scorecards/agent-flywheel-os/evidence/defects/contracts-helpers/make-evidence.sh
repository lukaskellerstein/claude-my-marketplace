#!/bin/bash
# Writes <evidence>/<id>.txt for each finding of unit contracts that a local
# run shows: the commands, their output as it came, and why it is wrong.
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(cd "$HERE/.." && pwd)"
RUN="$(cd "$HERE/../../.." && pwd)"

evidence() { # <file> <title> <why> <script>...
  local file="$1" title="$2" why="$3"
  shift 3
  {
    echo "$title"
    echo
    echo "<tree>     = $RUN/clean (read and imported only, no file of it changed)"
    echo "<evidence> = $OUT"
    echo "Run again: bash <evidence>/contracts-helpers/run.sh $*"
    echo "The outside world is faked with the project's own test fakes (flywheel/tests/conftest.py,"
    echo "services/flywheel-api/tests/test_evaluations.py and test_trainings.py); see contracts-helpers/loopkit.py and apikit.py."
    echo
    bash "$HERE/run.sh" "$@"
    echo "Why this is wrong: $why"
  } > "$file" 2>&1
  echo "wrote $file ($(wc -l < "$file") lines)"
}

evidence "$OUT/C-1.txt" \
  "C-1 (unit contracts): a training run for the agent claude-code writes its brain as AGENTS.md and .agents/skills/" \
  "the agent record of claude-code says its brain is CLAUDE.md and .claude/skills/ (trainable true), but the training Job gets only AGENT=claude-code, the adjuster is told the brain is brain/AGENTS.md, the loop drops the CLAUDE.md and .claude/skills/ files and uploads only brain/AGENTS.md and brain/.agents/skills/, and the evaluation job for runner.type claude-code gets that folder unchanged as parameters.brain. Not seen here (it needs the cluster's adapter and Claude Code itself): that Claude Code then loads nothing of it and scores like the bare agent." \
  C-1.loop.py C-1.api.py

evidence "$OUT/C-2.txt" \
  "C-2 (unit contracts): one failed poll of the API ends the whole training run" \
  "one 502 on one poll ends the run: main() exits 1 and the MLflow run is FAILED with no brain scored, though the next poll would have read the completed evaluation; nothing retries, and no call stops the 2 evaluations that were started. The same run without the fault finishes with both brains scored." \
  C-2.loop.py

evidence "$OUT/C-3.txt" \
  "C-3 (unit contracts): a training start with only iterations 1 is refused for a patience the caller never sent" \
  "the API refuses {\"iterations\": 1} with 422 for its own default patience 2, while the loop itself runs ITERATIONS=1 with its default PATIENCE=2 to the end (the Job template of deploy/ sets exactly that); a one-step run starts through the API only when the caller also sends patience 1." \
  C-3.api.py C-3.loop.py

evidence "$OUT/C-4.txt" \
  "C-4 (unit contracts): the loop crashes when a completed evaluation comes back with tasks null" \
  "the API answers a completed evaluation with \"tasks\": null when one MLflow read fails on an empty cache, and the next read is whole again; wait() takes that answer as not ready and polls again, but the adjust step loops over the null and the run ends FAILED with TypeError 'NoneType' object is not iterable, after brain v0 was scored." \
  C-4.api.py C-4.loop.py

evidence "$OUT/C-5.txt" \
  "C-5 (unit contracts): a judge named score overwrites the brain's train score in MLflow" \
  "the import takes a judge named score, and the loop then writes that judge's mean (0.9) over the metric train/score, where the reward (0.5 for v0, 0.4 for v1) belongs; the API shows 0.9 as each brain's train score and as the best and leaves the judge out of train_judges, while the loop reverted v1 on 0.4 against 0.5." \
  C-5.loop.py C-5.api.py

evidence "$OUT/C-6.txt" \
  "C-6 (unit contracts): a training run starts for an agent whose record says trainable false" \
  "the agent's record says brain.trainable false (\"a training run may change it\" is the field's meaning in agents.py), yet the start answers 201 and creates the training Job for it: nothing reads the flag." \
  C-6.api.py

# C-7 is not shown: only the API's half can be run here. Kept beside the helpers, not as evidence of the finding.
{
  echo "C-7 (unit contracts), NOT shown. The part a local run reaches:"
  echo
  bash "$HERE/run.sh" C-7.api.py
  echo "The finding's wrong behavior is that the evaluation's pod has no opencode CLI, so no task's agent starts."
  echo "That needs the pod's image on a cluster; it was not seen here."
} > "$HERE/C-7.partial.txt" 2>&1
echo "wrote $HERE/C-7.partial.txt"
