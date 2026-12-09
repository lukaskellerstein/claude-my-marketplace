# Round 6: results at the first finish line

Songthrush, a music school system of about 17 parts ([`IDEA.md`](https://github.com/lukaskellerstein/spex-songthrush/blob/main/IDEA.md)),
built end to end by five tools and one spex variant. Every run: Sonnet 5.5, effort medium, auto
mode, the default output style, its own git worktree in
[spex-songthrush](https://github.com/lukaskellerstein/spex-songthrush) (branch `whole/<tool>`), and
the owners' whole answer sheet ([`ANSWERS.md`](ANSWERS.md)) in its first message, so every tool had
to build the same product: React with TypeScript, a gateway, four FastAPI services (identity,
school, billing, messages) with a PostgreSQL database each, NATS for the events, Docker Compose and
Kubernetes files. The run sheet: [`BRIEF.md`](BRIEF.md).

Each run stopped when the tool said the whole idea was built. No run got the owner events A and B,
so this is the first finish line only, and it is the same for all six.

## The table

| Run | Code Judge | Works | Code | Tests | Checklist (of 60) | Defects shown | Build cost | Working time | Wall time | Sessions |
|:--|--:|--:|--:|--:|--:|:--|--:|--:|--:|:--|
| **spex-lean** (spex 4.2, one `/spex:build all` session) | **69.8** | 73 | 65.2 | 70 | 58 | 7 P1, 17 P2 | 9.57 USD | 76 min | 121 min | 1 |
| spex 4.2 (one `/spex:build` per epic, `/clear` between) | 66.3 | 71 | 63.6 | 60 | 59 | 2 P1, 10 P2 | 23.93 USD | 153 min | 520 min | 18 |
| Plain Claude Code | 59.0 | 67 | 73.1 | 16.7 | 58 | 3 P1, 10 P2 | 8.27 USD | 45 min | 76 min | 1 |
| Superpowers 7.0.2 | 59.0 | 67 | 59.1 | 40 | 58 | 3 P1, 10 P2 | 11.66 USD | 68 min | 138 min | 1 |
| BMAD 7.1.0 | 54.4 (see limits) | 65 | 72.3 | 0 | 59 | 0 P1, 8 P2 | 121.41 USD | 524 min | 1141 min | 1 + 40 subagents |
| spec-kit 1.2.5 | 51.9 | 63 | 67.5 | 0 | 54 | 12 P1, 15 P2 | 19.61 USD | 102 min | 221 min | 1 |

- **Defects shown** in this table is wrong for four of the six runs, and the Defects line gave 0 of
  25 to all of them. Both are repaired in ["The same runs, with the defects counted"](#the-same-runs-with-the-defects-counted).
  The number of round 6 is in ["The defects part judged again"](#the-defects-part-judged-again-the-number-of-round-6).
- **Build cost:** the tool's sessions priced at list prices ([`tools/cost5.py`](../../tools/cost5.py)).
  **Working time:** the gaps of 3 minutes or less between events, so the time a tool waited for
  the owner does not count. **Wall time:** first to last event.
- **Code Judge** 0.1, task file [`code-judge/run/songthrush-r6-first.yaml`](code-judge/run/songthrush-r6-first.yaml)
  (60 items, written before any tester walked a result), every score judged by Sonnet 5.5 at
  effort medium. Only Works (35), Code (25) and Tests (15) count; Docs and Ship show but do not
  count. Scorecards: `code-judge/run/<run>/scorecard.md`.
- **Tests** is the share of planted bugs that the project's own tests catch. The judge plants 10; a break that does not apply to the code is dropped, so a run can have fewer valid breaks.

| Run | Runs line (install · start · build · lint · tests) | Planted bugs caught | Lines of code (py, ts, tsx, js) | Commits |
|:--|:--|--:|--:|--:|
| spex-lean | ✓ ✓ ✓ ✓ ✓ | 7 of 10 | about 13,600 | 26 |
| spex | ✓ ✓ ✗ ✓ ✓ | 6 of 10 | about 20,000 | 22 |
| plain | ✓ ✓ ✗ ✗ ✓ | 1 of 6 valid | about 14,800 | 5 |
| Superpowers | ✓ ✓ ✗ ✗ ✓ | 4 of 10 | about 8,500 | 11 |
| BMAD | ✓ ✓ ✗ ✗ ✗ | 0 of 9 valid | about 48,200 | 31 |
| spec-kit | ✓ ✓ ✗ ✓ ✗ | 0 of 10 | about 19,100 | 20 |

## The same runs, with the defects counted

Added on 2026-12-06, after the round. No judge ran again: the same agent results, counted again by
Code Judge 0.2.0 (rubric 2). The table above stays as it was judged.

Three things were wrong with the Defects line of Code Judge 0.1:

- **It was dead.** `25 − 10 for each P1 − 5 for each P2` is 0 after one P1 and three P2. All six
  runs got 0 of 25, so up to 11.7 points of the total told no run from another.
- **Reviewers of two units gave the same ids.** The units `backend` and `backup` both got the
  prefix `BAC`, and five `services/…` units all got `SER`. A proof then found the wrong finding, and
  different defects counted as one. spec-kit showed 26 defects where 44 were shown; spex 12 for 15;
  Superpowers 13 for 18; BMAD 8 for 9. plain and spex-lean had no shared id.
- **One defect at two lines counted twice.** spex-lean showed 24 defects, and 19 are different.

What rubric 2 does: the budget of the line grows with the checklist (4 penalty points for each of
the 60 items, so 240), a finding is found by its reviewer and its id, and a last agent, the merger,
joins the shown findings that one change of the code repairs. The merger ran on copies with no tool
name in them (Sonnet 5.5, effort medium).

| Run | Code Judge 0.1 | Different defects | Defects line, of 25 | Code Judge 0.2 | Build cost |
|:--|--:|:--|--:|--:|--:|
| **spex-lean** | 69.8 | 6 P1, 13 P2 | 12.0 | **75.4** | 9.57 USD |
| spex 4.2 (one session per epic) | 66.3 | 3 P1, 12 P2 | 15.6 | 73.6 | 23.93 USD |
| Plain Claude Code | 59.0 | 3 P1, 10 P2 | 16.7 | 66.8 | 8.27 USD |
| Superpowers 7.0.2 | 59.0 | 3 P1, 13 P2 | 15.1 | 66.0 | 11.66 USD |
| BMAD 7.1.0 | 54.4 | 0 P1, 8 P2 | 20.8 | 64.1 | 121.41 USD |
| spec-kit 1.2.5 | 51.9 | 12 P1, 23 P2 | 0.5 | 52.1 | 19.61 USD |

- The order of the runs is the same as before. spex-lean leads plain by 8.6 points (10.8 before),
  and the two spex runs are the same outcome (1.8 apart).
- BMAD has the fewest defects and gains the most (9.7). It stays under plain, because its Tests
  angle is still 0 (see the limits).
- Scorecards, the merger's groups and the recounted findings: `code-judge/rubric-2/<run>/`.

Limits of these numbers:

- **The rule was set after the results were known.** The "4 for each item" is a pick of 2026-12-06,
  made with these six runs in view. It is fixed from round 7 on.
- **A defect count is a sample.** Each reviewer reports at most 8 findings, and each code unit has
  its own reviewer. spec-kit's tree has 10 code units and 11 reviewers, spex-lean's has 3 and 4.
  So a tree that is split into more units can show more defects, and three of spex-lean's four
  reviewers stopped at 7 or 8. The next section repairs this with reviewers by code size.
- **Shared evidence files.** Where two reviewers gave one id, their reproducers wrote one evidence
  file, so one proof is kept on disk and the others are only in the reproducers' result files.
  The merger got no file for those findings and decided from the reproducer's own line.
- One review pass, one merge pass. In spex-lean alone, two defects got P1 from one reviewer and P2
  from another. A group counts with the higher one.

## The defects part judged again: the number of round 6

Added on 2026-12-06. This is the number of round 6 (the owner's pick), and the one that round 7
compares with.

Code Judge 0.2 also changes who reviews: one reviewer for each slice of about 3,000 lines of code
that is not a test, and one more for the contracts between the parts, in place of one reviewer for
each code unit. Only the defects part ran again (`/code-judge:defects`: the reviewers, the
reproducers and the merger), on the scored commits (tags `r6-<run>`), started by
[`tools/round6-judge-2.sh`](../../tools/round6-judge-2.sh) with Sonnet 5.5 at effort medium.
Asked, Runs, Code and Tests are the first judge's, and the script checks that they did not change.

| Run | Code lines (no tests) | Reviewers, pass 1 → 2 | Defects shown | Defects line, of 25 | Code Judge 0.2, pass 1 | **Code Judge 0.2, pass 2** | Build cost |
|:--|--:|:--|:--|--:|--:|--:|--:|
| **spex-lean** | 9,430 | 4 → 5 | 0 P1, 6 P2 | 21.9 | 75.4 | **80.0** | 9.57 USD |
| spex 4.2 (one session per epic) | 13,098 | 5 → 6 | 1 P1, 7 P2 | 20.3 | 73.6 | 75.8 | 23.93 USD |
| Superpowers 7.0.2 | 5,785 | 5 → 3 | 1 P1, 5 P2 | 21.4 | 66.0 | 69.0 | 11.66 USD |
| Plain Claude Code | 12,298 | 4 → 6 | 1 P1, 9 P2 | 19.3 | 66.8 | 68.0 | 8.27 USD |
| BMAD 7.1.0 | 26,173 | 9 → 10 | 1 P1, 5 P2 | 21.4 | 64.1 | 64.4 | 121.41 USD |
| spec-kit 1.2.5 | 12,982 | 11 → 6 | 3 P1, 10 P2 | 16.7 | 52.1 | 59.7 | 19.61 USD |

- **Why pass 2 and not the mean of both.** In pass 1 the number of reviewers followed how a tool
  split its folders, not how much code it wrote: spec-kit got 11 reviewers for 12,982 lines, plain
  4 for 12,298. More reviewers find more defects, so spec-kit's Defects line fell to 0.5. In pass 2
  every run gets about one reviewer for each 3,000 lines. A mean keeps half of the old bias.
- The order is the same as in pass 1. Only plain and Superpowers change places, 1.0 apart, which
  is the same outcome.
- plain's P1 is the secret that the secret scan found in a file. The scan adds one P1 to the count.
- Pass 2 cost 22.75 USD for the six runs, 2.58 to 5.61 USD each. Records:
  `code-judge/run-2/<run>/` (scorecard, evidence, the agents' results), logs in
  `code-judge/run-2/logs/`.

Limits of these numbers:

- **Two passes find different defects.** Of the defects that pass 2 showed, only 3 of 6
  (spex-lean), 1 of 9 (plain) and 2 of 6 (Superpowers) were also shown in pass 1.
- **A slice reviewer reads less and finds about half as much.** Its context peaked at 70k to 120k
  tokens, against 140k to 250k for a unit reviewer of pass 1. None of the 6 P1 that pass 1 proved
  in spex-lean came back: all six go across files (billing events, the yearly purge, page state).
  So the Defects line of every run is kinder than a deeper review gives, by an amount that differs
  from run to run.
- **The noise of one pass, measured on two runs.** A second pass 2 of plain and spex-lean
  (`round6-judge-2.sh again`, 7.07 USD, records in `code-judge/run-2/<run>-b/`) moved the total of
  plain from 68.0 to 67.0 (1 P1 and 13 P2 shown, against 1 and 9) and of spex-lean from 80.0 to
  78.8 (1 P1 and 9 P2, against 0 and 6). The gap between the two runs stayed at about 12 points.
  But the two passes show only 4 of the same defects for plain and 2 for spex-lean. So the count
  is stable and the list is not: each pass shows a different part of a larger set of defects. The
  same defect can also get P1 in one pass and P2 in another: in spex-lean, the billing events that
  stop on a missing price, and the parent page that goes back to the start on a reload. Two runs
  are a small sample. They say that one pass moves a total by about 1 point, so a gap of 2 or 3
  points between two runs is the noise of the judge, well inside the 5 points of "the same
  outcome". The number of round 6 stays at one pass for each run.
- The slices, like the "4 for each item", were picked with these six runs in view. Both are fixed
  from round 7 on.

## Against the rule

"Cheaper and faster at the same quality, or far better at more cost." Code Judge's compare limits:
5 points or less is the same outcome; 15 points or more is far better, at up to 1.25 times the cost.
The gaps use the number of round 6 (Code Judge 0.2, pass 2). The verdicts are the same as with
Code Judge 0.1.

| Run | Against plain | With Code Judge 0.1 | Verdict |
|:--|:--|:--|:--|
| spex-lean | +12.0 points at 1.16× the cost, 1.7× the working time | +10.8 | better, but not "far better" (needs 15), and more costly and slower: plain wins |
| spex | +7.8 at 2.9× | +7.3 | better, but far too costly |
| Superpowers | +1.0 at 1.4× | 0 | the same outcome, more costly |
| BMAD | −3.6 at 14.7× | −4.6 | the same outcome, at 15 times the cost |
| spec-kit | −8.3 at 2.4× | −7.1 | worse and more costly |

By `compare` (`plugins/code-judge/src/compare.ts`), plain wins every row. A gap of more than 5 and
less than 15 points wins only at no more cost and no more working time, and the 1.25 limit holds
only for a gap of 15 points or more. (Corrected 2026-12-09: the spex-lean row said "within the cost
limit".) The Code angle, judged again on 2026-12-09, puts spex-lean at +14.1, and the verdict stays:
see [`../round-7/RESULTS.md`](../round-7/RESULTS.md#code-start-against-c).

## spex against spex-lean

The same plugin (spex 4.2, frozen copy [`spex-4.2/`](spex-4.2/README.md)), the same first message,
the same answers. One difference: how the owner ran the build.

- **spex:** `/spex:build` with no argument, which builds one epic and stops; then `/clear` and the
  next `/spex:build`. 17 build sessions, each one reading the specs, `CHANGES.md` and the code it
  needed again from nothing.
- **spex-lean:** `/spex:build all` once. One session built all the epics, and Claude Code compacted
  its context on its own when it filled.

| | spex | spex-lean | Change |
|:--|--:|--:|--:|
| Build cost | 23.93 USD | 9.57 USD | −60 % |
| Working time | 153 min | 76 min | −50 % |
| Wall time | 520 min | 121 min | −77 % |
| Code Judge 0.1 | 66.3 | 69.8 | +3.5 (the same outcome) |
| Code Judge 0.2, pass 2 (the number of round 6) | 75.8 | 80.0 | +4.2 (the same outcome) |
| Planted bugs caught | 6 | 7 | |
| Lines of code | about 20,000 | about 13,600 | −32 % |

Every fresh session pays to write its whole context into the prompt cache again; one long session
keeps re-reading the cache at about 1/20 of that price. The split cost more than half of the money
and bought no quality.

## Limits

- **One run of each tool.** A gap can be the noise of the tool.
- **First finish line only.** No run got Event A or B ([`BRIEF.md`](BRIEF.md)), so items EA1 and EB1
  to EB3 are out of the task file. Round 7 runs both events, and a third one
  ([`../round-7/BRIEF.md`](../round-7/BRIEF.md)).
- **BMAD's Tests score is too low.** Inside the judge, every BMAD test suite failed with `could not
  translate host name "test-postgres"`, a DNS fault of the Podman VM that ran five judges at once.
  Run alone afterwards on the same commit, all 35 of its tests pass. Its score was not made again
  (the owner's call), so its Tests angle was never really measured. Each 10 % of breaks caught
  adds 2 points to the total, and a passing test run adds 1.4: at plain's catch rate BMAD would
  score about 59, at spex-lean's about 70 (Code Judge 0.1). With the number of round 6 that is
  about 69 and about 80, so BMAD's place under plain is not a measured result.
- **BMAD went over the time limit:** 8.7 h of working time and 19 h of wall time, against the
  brief's 8 h.
- **spex-lean was judged twice.** The first judge's install was `docker compose build` only, so its
  web tests could not run (`vitest: command not found`), and it scored 51.8
  ([`code-judge/failed-starts/spex-lean-no-npm-ci/`](code-judge/failed-starts/spex-lean-no-npm-ci)).
  The table uses the second judge, with `npm ci` in `web` first, as spec-kit's result file had.
  spex-lean's README does not name that step.
- **spec-kit's own tests fail** on a fresh checkout (`ModuleNotFoundError` for `common` and
  `sqlalchemy`). It never ran `/speckit-clarify` or `/speckit-converge`, and its questions got the
  answer "go with your picks".
- **Superpowers** got a first message without the line "Build the whole Songthrush system
  described in IDEA.md.", and part of its run used Opus 5.5.
- **All five composes name their project `songthrush`**, so the tools shared one Docker project
  name while they ran at the same time.
- **Judges cut off and resumed.** The first judge runs of plain, spex, spec-kit and Superpowers
  stopped after their judges and reviewers. They were resumed from step 3, so their testers walked
  a fresh start of the product. spec-kit's testers used port 4723, because port 4713 was held by a
  stale rule in the Podman VM.
- **Screenshots and project copies** of the judges are not in this folder (about 3 GB); the text
  evidence, the agents' results and the scorecards are.

## How the scores were made

- The result files (`code-judge/run/<run>.yaml`) give the commit, the install, the start
  ([`compose-run.py`](code-judge/run/compose-run.py): `docker compose up`, stopped cleanly), the
  health address and the test command of each run.
- Each judge ran in its own compose project (`cj6<run>`) and port, through
  [`tools/spexrun.sh`](../../tools/spexrun.sh) with `MODEL=claude-sonnet-5-5 EFFORT=medium`,
  started by [`run-all.sh`](code-judge/run/run-all.sh), [`run-one.sh`](code-judge/run/run-one.sh) and
  [`run-resume.sh`](code-judge/run/run-resume.sh).
- Code Judge got one fix during the round: a port that is still held a few seconds after a stop
  (the Podman port forwarder) is now waited for up to 60 s (`portStaysBusy`, `plugins/code-judge/src/runs.ts`).
- Attempts that failed before a score are in [`code-judge/failed-starts/`](code-judge/failed-starts).
- Frozen on 2026-12-06 ([`tools/round6-freeze.sh`](../../tools/round6-freeze.sh)): the tag `r6-<run>`
  in spex-songthrush is the scored commit of each run (`r6-plain`, `r6-speckit`, `r6-superpowers`,
  `r6-spex-lean`, `r6-spex`, `r6-bmad`). What git does not hold in a worktree, such as the Beads
  database of the two spex runs, is copied to `~/.cache/spex-bench/round-6/freeze/`.
