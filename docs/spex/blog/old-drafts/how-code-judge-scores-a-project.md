---
title: 'How Code Judge scores a project'
description: 'A blind review on a 1-to-5 scale told me two results were the same. A scorer that runs the app, plants bugs and walks a checklist in a browser told me they were not. What Code Judge measures, how a script and a few dozen agents turn that into one number from 0 to 100, and every way it went wrong on a real benchmark.'
pubDate: '2026-12-05T10:00:00Z'
tags: ['ai', 'claude-code', 'evaluation']
---

In [the first post](/blog/nine-ways-to-build-one-tea-shop/) I compared AI coding tools on a
small tea shop. For two rounds the quality column came from one reviewer agent per result,
on a 1-to-5 scale. It said spex 4.0 and plain Claude Code were the same, with plain one point
ahead. Then I scored the same two results with Code Judge, and spex's tests caught 9 of 10
planted bugs where plain's caught 4. The coarse ruler could not see that.

This post is about the ruler. Code Judge is a Claude Code plugin I wrote for the benchmark. It
is public, in my [plugin marketplace](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/code-judge),
and every scorecard in this series came out of it.

## One rule for the design

> A script measures everything a script can measure. Agents judge only what needs judgment —
> and every point they take away must name a file and a line.

Agents are good at reading code and bad at being consistent. So the design keeps them on a
short leash: they read a blind copy, they answer a fixed rubric, they must cite evidence, and
three of them judge the same thing so that one odd run does not decide.

## Five angles

| Angle | The question | Measured by |
|:--|:--|:--|
| **Works** | Does the product do the job, run, and hold no real defect? | a script runs it; testers walk a checklist; reviewers find defects and a second agent must show each one |
| **Code** | Is the code clean, SOLID, easy to read, simple, and on the agreed technologies? | three judges per unit of code; metrics can cap a level |
| **Tests** | Do the project's own tests notice when the code breaks? | ten planted bugs, one at a time |
| **Docs** | Can a new person trust the docs and the history? | a script runs the commands the docs give; one judge reads the rest |
| **Ship** | Can the product run on another machine? | a script builds the images and checks the definitions |

In benchmark mode — a **task** that several tools built — only Works, Code and Tests count,
with weights 35, 25 and 15. Docs and Ship are measured and shown, but a task file has to ask
for them before they count. In my benchmark it did not: every tool got the same brief, and I
cared whether the thing works, whether the code holds up, and whether its tests protect it.

## Works: the checklist, the defects, the runs

Works is 100 points from three lines.

**Asked, 60 points.** The task file holds a checklist written from the idea, the owners'
decisions and the brief — and written before any tester touched a result. The music school in
the third post has 60 items. Most are walked in a real browser:

```yaml title="songthrush-r6-first.yaml (excerpt)"
- { id: A1, how: browser, text: 'A parent signs in with a one-time link from an email in the outbox, with no password' }
- { id: T3, how: browser, text: 'The office can put lessons only into the hours that the teacher gave for that building' }
- { id: P1, how: browser, text: 'The office can close a month only when every lesson of it is marked, and a closed month never changes' }
- { id: S3, how: file,    text: 'The services send events through NATS, and each event has a written contract: its name, its fields and its sender' }
```

Two tester agents walk the list, each alone, with Playwright, and save a screenshot or a
command output for every item. When they disagree, a third tester decides. An item passes only
if a tester **saw** it: "the code looks right" is a fail. A typical fail reads like this one,
from plain Claude Code's scorecard:

> **T3 ✗** — offers and weekly time changes outside the teacher's hours are refused, but moving
> a cancelled group lesson to Saturday 09:00, when David Pokorny gave no hours, was accepted in
> the UI (`lessons.py:180-196` has no availability check).

**Defects, 25 points.** One reviewer per unit of code, plus one for the contracts between
units, reads the code and reports defects as P1 (serious) or P2. Then the important part: a
**reproducer** agent must make each finding visible — a failing request, a script, a test. A
finding nobody can show does not count. Each shown P1 takes 10 points, each P2 takes 5. On a
system of real size this line is almost always 0; it separates small projects, and it fills the
scorecard with a list worth reading:

> defect P1 — Changing a weekly time erases excuses and make-up rights
> (`backend/school/school_app/joining.py:361`) → `evidence/defects/BAC-1.txt`

**Runs, 15 points.** Five checks a script runs on a clean checkout: install, start, typecheck
or build, lint, and the project's own tests. Each is 3 points. A build that fails because
`tsc` is strict is a fail, the same as for a new developer.

## Code: three judges, the median, and caps

The script maps the project into **units** — the web app, each service, the gateway — and three
judge agents score each unit, in parallel, on five values from 1 to 5: clean, SOLID, easy to
read, simple, and follows the agreed technologies. Each value is worth 20 points.

- **The median counts.** One generous or harsh run does not move the score. When the three
  runs differ by two levels, the value is marked `unstable`.
- **Every level under 5 must cite a file and a line.** A script checks that the place exists.
  A reason with no real place is dropped, and a judge left with no reason runs again.
- **Metrics can cap a level.** Copied code, an import cycle, a very long or very complex
  function, or a dependency no file uses caps the matching value, whatever the judges say.
- **The judges read a blind copy.** No `specs/`, no `.specify/`, no `.claude/`, no `_bmad/`,
  and the tool's ids in the code (`FR-012`, `T031`) are hidden. A judge cannot tell which tool
  wrote the code, so it cannot like spec-kit's code because it is spec-kit's.

## Tests: plant ten bugs

This is the angle that changed my mind about planning tools, so it is worth the detail.

1. The script picks ten **places** in the code, plus four spares, spread over the units. The
   pick is a fixed hash of the file and the line, so every tool gets the same treatment and a
   second score picks the same places.
2. A **breaker** agent writes one small, realistic break for each place: turn a condition
   around, move a limit by one, remove a guard, skip a call, return early. Each break must
   change something a user would see, and the breaker never reads the tests.
3. The script applies each break **alone**, checks that the code still builds, and runs the
   project's own test command.
4. A break is **caught** when more tests fail than before it. The score is caught ÷ valid × 100.

A break that does not apply or does not build is dropped, so a project can end up with fewer
than ten valid breaks. A test command that is red before any break still counts — a break is
caught if it makes the red worse — and a flaky test costs 20 points.

Coverage is shown and earns nothing. A suite can cover every line and catch nothing; planted
bugs measure what a test suite is *for*.

## Docs and Ship

**Docs** has four lines of 25: *Start* (the script runs the install, start and test commands
the README gives, on a fresh copy), *Truth* (does what the docs say match the code), and
*Architecture* and *History* (specs, decision records, a changelog), read by one judge.

**Ship** has five lines of 20: are the deployment files present, do the images build, are the
definitions valid (`kubeconform` for Kubernetes files), are they safe (no secret in a
definition, no root user, a fixed tag on the base image), and is there CI. A Helm chart
earns no more than a compose file: more infrastructure is not more points.

## Comparing two results

A score alone does not rank tools — cost does too. So `compare` does not print score per
dollar. It applies the rule I hold every tool to, with three limits:

| The gap between two totals | Verdict |
|:--|:--|
| 5 points or less | The same outcome. The cheaper, faster result wins |
| 15 points or more | The better result wins, if it costs at most 1.25 times as much |
| in between | The better result wins only if it is not more costly and not slower |

With one run per tool, `compare` also says out loud that the gap can be noise.

## What one score costs

One score on the music school started 20 to 60 agents, depending on how many units the
project had: three judges and a reviewer per unit, a reproducer per reviewer with findings,
a breaker, a docs judge and two or three testers. On Sonnet 5.5 at effort medium, a full
score cost 14 to 22 USD and took one to three hours — more than plain Claude Code spent
building the whole system.

That is the honest price of a ruler that runs the product. A one-shot review is cheaper and,
as the first post showed, it can rank two results the wrong way round.

## Where it went wrong

Code Judge is version 0.1, its self-test has not run in full, and its weights are a first
guess. Round 6 — six results, judged in parallel on one laptop — found every weak joint. I
list them because a score is only as good as its failure log.

- **Too-early port check.** The judge stops the product by killing its process group, then
  checks that the port is free. Docker Compose needs longer than half a second, and the
  Podman port forwarder holds a port for a few seconds after that. The next start found the
  port busy and the score stopped. Fix: a small wrapper that runs `docker compose down` in its
  own session, and a judge that waits up to 60 seconds for a port to free.
- **A DNS fault that looked like failing tests.** BMAD's tests run in containers. Inside the
  judge, with five other stacks up, every suite failed with `could not translate host name
  "test-postgres"`. Alone, on the same commit, all 35 pass. Its Tests score of 0 is the
  machine's fault, not BMAD's — and the scorecard cannot tell the difference.
- **My own result file.** spex-lean's first score was 51.8. The install step I wrote for it
  did not install the web packages, so its tests stopped at `vitest: command not found`. With
  `npm ci` added, as spec-kit's result file already had, it scored 69.8. The project's README
  does not name that step either, so both sides share the blame — but an 18-point swing from
  one install line is the clearest lesson of the round: **check the runs line before you
  read a total.**
- **A session that died.** All six judges ran under one Claude Code session; when it ended,
  they ended. The steps are scripted, so I could resume four of them from the agent step with
  their judges' results kept. Their testers walked a fresh start of the product.

None of these changes a ranking in the third post except where I say so there. All of them
are written next to the numbers, in
[`RESULTS.md`](https://github.com/lukaskellerstein/claude-my-marketplace/blob/main/docs/spex/data/round-6/RESULTS.md).

## Try it

```text
/plugin install code-judge --marketplace lukaskellerstein/claude-my-marketplace
/code-judge:score .
```

On a folder, it scores all five angles. For a benchmark, give it a task file and one result
file per tool; the [README](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/code-judge)
shows both. It runs the install, the start and the tests of the project outside the sandbox,
so only score code you trust to run.

Next: [the music school](/blog/a-music-school-six-builds/), where planning finally paid off —
once I stopped splitting it into sessions.
