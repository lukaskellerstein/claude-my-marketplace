---
name: defects
description: Run only the defects part of a finished Code Judge run again (the reviewers, the reproducers and the merger), and compute the scorecard again with every other result as it is. For a run that still has its copies of the code, after a change to how defects are found or counted. It skips the judges and the testers, which are most of the time of a score. Use when the user says "code-judge defects" or "run the defects part again".
argument-hint: "--out <run folder>"
disable-model-invocation: true
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/scripts/code-judge.mjs *), Bash(node ${CLAUDE_PLUGIN_ROOT}/scripts/code-judge.mjs *), Agent
---

# code-judge defects

`CJ` = `${CLAUDE_PLUGIN_ROOT}/scripts/code-judge.mjs` (it runs as it is). You orchestrate. The
script computes every number, and the agents judge. You never read the code, never judge it,
never compute a number and never fix anything. `OUT` is the run folder that the person gave.

## Steps

1. `CJ defects-again --out OUT`. It checks that the run has its copies of the code, and it
   removes what the reviewers, the reproducers and the merger wrote the first time, and
   the old scorecard. It prints the mode. An error: stop, and say it.
2. Task mode only: `CJ up --out OUT`, outside the sandbox. It leaves the product running.
   - `port … is busy`: stop. Tell the person which port to free.
3. `CJ plan --out OUT --only reviewer`. Each line is `<agent type> | <brief>`. Start every
   agent in one message, in the foreground, each with its brief as it is. Start no other
   agent of a score: no judge, no tester, no breaker.
4. `CJ check-evidence --out OUT`. Ignore a `RERUN:` line: the judges are not part of this.
5. A `SHOW:` line names reviewers with findings: start one `code-judge:reproducer` for each
   name, in one message, with `OUT unit=<name>`. Then run `check-evidence` again.
6. A `MERGE:` line: start one `code-judge:merger` with `OUT`. Then run `check-evidence`
   again: findings with one cause count one time.
7. Task mode only: `CJ down --out OUT`, outside the sandbox.
8. `CJ total --out OUT`. It writes `scorecard.json` and `scorecard.md` again, and prints
   the scorecard.

## Rules

- An agent that fails or returns nothing: do not do its job. Go on.
- Never `ScheduleWakeup`, never a background agent.
- Stop the product (`CJ down --out OUT`) when you stop early in task mode.

## Reply

The scorecard as the script printed it, with no word changed. Then one line:
`Scorecard: OUT/scorecard.md`.
