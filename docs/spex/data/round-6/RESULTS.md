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

## Against the rule

"Cheaper and faster at the same quality, or far better at more cost." Code Judge's compare limits:
5 points or less is the same outcome; 15 points or more is far better, at up to 1.25 times the cost.

| Run | Against plain | Verdict |
|:--|:--|:--|
| spex-lean | +10.8 points at 1.16× the cost, 1.7× the working time | better, and within the cost limit; not "far better" (needs 15) |
| spex | +7.3 at 2.9× | better, but far too costly |
| Superpowers | 0 at 1.4× | the same outcome, more costly |
| BMAD | −4.6 at 14.7× | the same outcome, at 15 times the cost |
| spec-kit | −7.1 at 2.4× | worse and more costly |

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
| Code Judge | 66.3 | 69.8 | +3.5 (the same outcome) |
| Planted bugs caught | 6 | 7 | |
| Lines of code | about 20,000 | about 13,600 | −32 % |

Every fresh session pays to write its whole context into the prompt cache again; one long session
keeps re-reading the cache at about 1/20 of that price. The split cost more than half of the money
and bought no quality.

## Limits

- **One run of each tool.** A gap can be the noise of the tool.
- **First finish line only.** No run got Event A or B ([`BRIEF.md`](BRIEF.md)), so items EA1 and EB1
  to EB3 are out of the task file.
- **BMAD's Tests score is too low.** Inside the judge, every BMAD test suite failed with `could not
  translate host name "test-postgres"`, a DNS fault of the Podman VM that ran five judges at once.
  Run alone afterwards on the same commit, all 35 of its tests pass. Its score was not made again
  (the owner's call), so its Tests angle was never really measured. Each 10 % of breaks caught
  adds 2 points to the total, and a passing test run adds 1.4: at plain's catch rate BMAD would
  score about 59, at spex-lean's about 70.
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
