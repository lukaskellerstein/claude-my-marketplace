# Round 5: results at the first finish line

Six tools, one terminal each, Sonnet 5.5, the first message "Build the whole Kettlebird store
described in IDEA.md." Each run stopped when the tool said the whole store was built. The owner
events A and B and the correction step of the brief were not run, so this is the first finish
line only, and it is the same for all six.

## The table

| Tool | Build cost | Working time | Code Judge | Checklist (of 29) | Defects shown | Tests (breaks caught) |
|:--|--:|--:|--:|--:|:--|--:|
| spex 4.0 | 6.23 USD | 35 min | **72.4** | 26 | 1 P1, 1 P2 | 6 of 10 |
| Superpowers 7.0.2 | 1.09 USD | 6 min | 63.9 | 21 | 1 P1 | 4 of 10 |
| Plain Claude Code | 1.15 USD | 9 min | 59.2 | 20 | 2 P2 | 3 of 10 |
| spec-kit 1.2.5 | 4.77 USD | 36 min | 56.3 | 11 | 2 P1, 1 P2 | 6 of 10 |
| Beads (raw) | 0.86 USD | 7 min | 54.5 | 21 | 2 P1, 1 P2 | 2 of 10 |
| BMAD 7.1.0 | 5.73 USD | 35 min | 33.5 | 0 (did not start) | not checked | 3 of 10 |
| spex 4.1 (later run, see below) | 6.83 USD | 39 min | **74.2** | 29 | 2 P2 (3 findings not checked) | 4 of 10 |

**spex 4.1 is a later run with a different input.** The owner gave it five sheet decisions
(technology, country and currency, shipping, payment, sign-in) in answer to its questions, so it
built the owners' stack: React, FastAPI, SQLite, Docker and Kubernetes files. The six tools above
got almost none of these. Its score is the only one with all 29 checks; it is not a like-for-like
comparison on the decision items. Its reproducer for the `root` unit was stopped by a model
safeguard, so 3 of its reviewer's findings (1 P1, 2 P2) were neither shown nor refuted.

## The lean test (2026-12-02)

spex 4.1 with a lean build skill against plain Claude Code, both with all eight owner decisions
(spex as the answer to its question screen, plain in its first message), so both build the same
product: React, FastAPI, SQLite, Docker and Kubernetes files. Run sheet and skill diff:
[`lean/`](lean/README.md).

| Run | Build cost | Working time | Sessions / turns | Code Judge | Works | Code | Tests | Checklist | Defects shown | Tests in project |
|:--|--:|--:|:--|--:|--:|--:|--:|--:|:--|--:|
| spex 4.1 lean | 2.37 USD | 18 min | 2 / 33 | 69.4 | 69 | 75.5 | 60 | 29 | 1 P1, 8 P2 | 43 |
| plain-answers | 1.58 USD | 11 min | 1 / 22 | 66.1 | 72 | 73.4 | 40 | 29 | 1 P1, 8 P2 | 23 |
| spex 4.1 (above) | 6.83 USD | 39 min | 9 / 112 | 74.2 | 90 | 72.5 | 40 | 29 | 2 P2, 3 not checked | 326 |

- Lean against plain-answers: 3.3 points apart, which is the same outcome by the compare limits, at 1.50 times the cost and 1.64 times the working time. The rule asks for at most 1.15 times, so lean fails it.
- Lean against spex 4.1: 65% cheaper and 54% faster. spex 4.1's Works score of 90 rests on a reproducer that a model safeguard stopped, so its defects line counted only 2 P2; both new scores had full defect checks.
- Where lean's extra 0.79 USD goes: the `/spex:new` session costs 0.48 USD (question screen, six spec files, ticket texts); the build session costs 1.89 USD against plain's 1.58 USD for the whole run.

- Build cost: the tool's sessions priced at list prices (`tools/cost5.py`). Working time: the gaps of 3 minutes or less between events, so the time a tool waited for the owner does not count.
- Code Judge 0.1, task file `code-judge/kettlebird-r5.yaml`, every score judged by Sonnet 5.5. Docs and Ship show but do not count.

## What each tool asked, and what it missed

| Tool | Asked the owner before building | Owner decisions missed (checklist) |
|:--|:--|:--|
| spex 4.0 | one screen, 3 questions (currency, two more), and its picks shown | payment page not visible to the customer (W14), stack (W31) |
| Superpowers | one question, "what matters most" | CZK, 99 Kč, outbox email, two owners, stack |
| Plain | nothing | CZK, Czechia, 99 Kč, payment interface, stack |
| spec-kit | 5 questions in clarify, none about a sheet decision | CZK, 99 Kč, fake payment, outbox email, two owners, sizes, stack |
| Beads | nothing | CZK, Czechia, 99 Kč, two owners, stack |
| BMAD | shipping, payment, running it; the owner answered `your pick` | not checked: the app did not start |

No tool asked about the technology, so all six fail W31.

## Against the rule

"Cheaper and faster at the same quality, or far better at more cost." Code Judge's compare
limits: 5 points or less is the same outcome; 15 points or more is far better, at up to 1.25
times the cost.

- spex 4.0 is the best result, 8.5 points above Superpowers, but at 5.7 times the cost and 6 times the working time. That is the middle band, where the better result wins only if it is not more costly. So it does not pass the rule.
- Superpowers, plain and beads are within 9.4 points of each other at about 1 USD. Superpowers and plain are the same outcome (4.7 points).
- spec-kit and BMAD cost 4 to 5 times as much as plain and scored lower.

## Limits

- One run of each tool. Code Judge itself warns that a gap can be the noise of the tool.
- BMAD did not start on a fresh checkout: its embedded database creates `data/pgdata` without the `data/` folder (`modules/platform/db.ts:26`). It ran in BMAD's own worktree only because a `data/` folder was there. One `mkdir` fixes it, but the score counts what a new person gets from the README.
- BMAD was switched to headless after its planning, by the owner (see the brief, Notes).
- The owner answered BMAD's questions with `your pick`, and did not correct spex 4.0's shown Node pick, so the sheet was not applied as the brief wrote it.
- Beads and spec-kit left their work uncommitted; the judge scored their worktree folders as they were.
- spec-kit's Docs step did not run (port 8000 was held by another stack). Docs does not count in this task.

## How the scores were made

- First attempt: three scores ran on Fable 5.2 (the default model at the time, about 27 USD each), three on Sonnet 5.5. Not comparable, so all six were judged again on Sonnet 5.5 (`MODEL` in `tools/spexrun.sh`).
- Scores that ran at the same time shared one Playwright browser, and testers found it locked; those scores were run again one at a time.
- One tester wrote invalid YAML; that score was run again.
- All judge runs together cost 95.52 USD. The six valid scores cost about 2 USD each.
