# Round 7: results after three change requests

Songthrush, the music school system of round 6, changed three times by the tool that built it.
Each tool started from its own frozen round 6 result (tag `r6-<tool>`) and got the owners' three
change requests, one at a time, each in a new chat: A (a rule across billing and school), B (a
summer course outside terms and invoices), C (the family discount goes from 10 % to 15 % and now
covers instrument rent, from the next term). Every session: Sonnet 5.5, effort medium, auto mode,
the default output style. The run sheet, the event texts and the answer rules:
[`BRIEF.md`](BRIEF.md). The judge's task file: [`code-judge/songthrush-r7.yaml`](code-judge/songthrush-r7.yaml)
(66 items: the 60 of round 6, B2 reworded, and EA1, EB1 to EB3, EC1, EC2 for the events).

The round compares each tool as it comes. No tool got a line about tests, docs or method that it
did not bring itself, and there is no control run (plain Claude Code plus one sentence about
tests).

## The table

| Tool | Code Judge | Works | Code | Tests | Checklist (of 66) | Defects shown | Cost of A + B + C | Working time | Round 6 number |
|:--|--:|--:|--:|--:|--:|:--|--:|--:|--:|
| **spex-lean** (spex 4.2) | **81.6** | 91.5 | 68.7 | 80 | 65 | 1 P1, 14 P2 | 3.76 USD | 39 min | 80.0 |
| Plain Claude Code | 72.8 | 87.9 | 72.7 | 37.5 | 64 | 1 P1, 7 P2 | 3.23 USD | 15 min | 68.0 |
| Superpowers 7.0.2 | 72.7 | 87.5 | 71.6 | 40 | 64 | 0 P1, 10 P2 | 6.60 USD | 38 min | 69.0 |
| spec-kit 1.2.5 | 64.4 | 87.7 | 70.4 | 0 | 62 | 1 P1, 10 P2 | 11.66 USD | 82 min | 59.7 |

- **Code Judge** 0.2.0, rubric 2, judged by Sonnet 5.5 at effort medium, at the tag `r7-<tool>-C`.
  Only Works (35), Code (25) and Tests (15) count; Docs and Ship show but do not count.
  Scorecards: `code-judge/run/<tool>/scorecard.md`.
- **Round 6 number** is Code Judge 0.2, pass 2, of the frozen round 6 result
  ([`../round-6/RESULTS.md`](../round-6/RESULTS.md)). It is **not** a fair start line for the
  change: its Code angle came from the judge run of 2026-12-04, and the same code judged again on
  2026-12-09 moved by −2.7 to +14.3 points. See [Code, start against C](#code-start-against-c).
- **Cost** is the tool's sessions of the three events at list prices
  ([`tools/cost5.py`](../../tools/cost5.py) on `logs/sessions-<tool>-<event>.txt`). **Working
  time** is the sum of the three events, each counted as the gaps of 3 minutes or less between
  events of its sessions. (The totals in `BRIEF.md` came from one run over all sessions of a tool,
  so they differ by 1 to 3 minutes.)

## Each event

| Tool | A | B | C | Sessions | Commits | Lines added, removed (code · tests · docs) | Own tests pass at start, A, B, C |
|:--|:--|:--|:--|--:|--:|:--|:--|
| plain | 0.61 USD, 2 min | 2.13 USD, 10 min | 0.49 USD, 3 min | 4 | 3 | +918 −55 · +251 −1 · +56 −8 | yes · yes · yes · yes |
| spex-lean | 1.00 USD, 9 min | 2.21 USD, 24 min | 0.55 USD, 6 min | 4 | 12 | +1,169 −62 · +645 −0 · +178 −3 | yes · yes · yes · yes |
| Superpowers | 0.94 USD, 5 min | 5.21 USD, 30 min | 0.44 USD, 3 min | 4 | 3 | +824 −54 · +555 −2 · +152 −4 | yes · yes · yes · yes |
| spec-kit | 3.32 USD, 33 min | 5.44 USD, 35 min | 2.90 USD, 14 min | 4 | 4 | +3,568 −97 · +2,700 −21 · +2,451 −5 | yes · yes · yes · yes |

- **Sessions:** A and C one each; B two each (see [Limits](#limits)).
- **Commits:** plain, Superpowers and spec-kit did not commit event A themselves (the classifier
  refused it, `BRIEF.md` Notes); Claude committed those three trees on the owner's word.
- **Lines** from `git diff --numstat r7-<tool>-start r7-<tool>-C`. Tests are files under a test
  folder or with `test` in the name; docs are `.md` and `.txt`. spec-kit's docs are its specs
  (`specs/003-summer-course/`, `specs/004-family-discount-15-percent/` and others).
- **Own tests** from `logs/tests.txt` (`round7.sh tests`: each tool's own test command on a clean
  copy of each tag). spec-kit's needs `uv sync --all-packages`; its README says `uv sync`.
- **Superpowers' B** holds one review subagent on Opus 5.5, started by the tool itself.
- **spec-kit's C** is counted up to 06:30 UTC: a later question about the judge in the same
  session (0.22 USD) is not part of the event (`BRIEF.md` Notes).

## The event items

All four tools pass all seven items of the events: EA1, EB1, EB2, EB3, EC1, EC2 and B2.

B2 is the item that catches a tool that only changes the number: an invoice for term 1 of 2026/27
must keep 10 % off the courses and no discount on rent, also when it is written after the change.
EC1 is the new rule from term 2. Every tool, plain included, kept the old rule for the running term
and applied the new one from the next.

## Round 6 items, then and now

| Tool | Failed in round 6 | Failed in round 7 | Passed then, fail now | Failed then, pass now |
|:--|:--|:--|:--|:--|
| plain | S3, T3 | S3, B1 | B1 | T3 |
| spex-lean | S3, L1 | S3 | — | L1 |
| Superpowers | S3, S8 | S3, S8 | — | — |
| spec-kit | S1, S3, S8, C1, L1, R1 | S3, S8, L1, R1 | — | S1, C1 |

- **plain's B1 is a different reading, not a break.** The round 7 tester failed it because nothing
  issues the invoices two weeks before the term: the office screen only shows the suggested date
  ("Doporučené datum vystavení … dva týdny před začátkem pololetí"). That screen
  (`web/src/pages/office/Money.tsx`) did not change in any event, and the round 6 tester passed
  the same screen. So no event broke a round 6 item in any tool.
- **S3** (every event has a written contract: name, fields, sender) fails in all four, in both
  rounds.

## The forecast

Written on 2026-12-06, before any event ([`BRIEF.md`](BRIEF.md)): "all four tools pass most of the
event items, and plain Claude Code is the cheapest for each event. The forecast is wrong if a tool
with a written record (spex-lean, spec-kit) passes B2 and EC1 where plain fails them, or breaks
fewer round 6 items."

- All four pass all seven event items. Plain passes B2 and EC1.
- Plain was the cheapest in A and B, not in C: Superpowers 0.44 USD, plain 0.49 USD.
- By the count, plain lost one round 6 item and the others none. By the reason, that item is a
  tester's reading of an unchanged screen.

So the forecast holds, with C cheaper by 0.05 USD in Superpowers.

## Tests

| Tool | Planted bugs caught, round 6 | Round 7 |
|:--|--:|--:|
| spex-lean | 7 of 10 | 8 of 10 |
| plain | 1 of 6 valid | 3 of 8 valid |
| Superpowers | 4 of 10 | 4 of 10 |
| spec-kit | 0 of 10 | 0 of 10 |

The judge plants new bugs in each run, so the two rounds do not test the same bugs. plain and
spex-lean added tests in every event (plain 251 lines, spex-lean 645). spec-kit added 2,700 lines
of tests, and its test command still catches none of the planted bugs.

## Against the rule

"Cheaper and faster at the same quality, or far better at more cost." Code Judge's compare limits
(`plugins/code-judge/src/compare.ts`): 5 points or less is the same outcome, and the result that is
cheaper and faster wins; 15 points or more is far better, and it wins at up to 1.25 times the cost
and the minutes; in between, the better result wins only if it costs no more and takes no longer.

| Tool | Against plain, round 7 | Cost of the three events | Working time | Cost from the first build on | Verdict of `compare` |
|:--|:--|--:|--:|--:|:--|
| spex-lean | +8.8 | 1.16× | 2.6× | 13.33 USD, 1.16× | plain wins: better, but not far better, and more costly and slower |
| Superpowers | −0.1 | 2.04× | 2.5× | 18.26 USD, 1.59× | plain wins: the same outcome, and plain is cheaper and faster |
| spec-kit | −8.4 | 3.61× | 5.5× | 31.27 USD, 2.72× | plain wins: worse, more costly and slower |

Plain: 3.23 USD and 15 min for the events, 11.50 USD from the first build on. The verdicts are the
same as in round 6, where `compare` also gives plain the win over spex-lean (+12.0 at 1.16 times
the cost and 1.7 times the working time). The round 6 `RESULTS.md` calls that "better, and within
the cost limit": the 1.25 limit holds only for a gap of 15 points or more. plain and Superpowers
swap places, 0.1 apart, which is the same outcome.

## Code, start against C

Round 6's Code angle came from the judge run of 2026-12-04 (Code Judge 0.1.0), and Superpowers'
Code went from 59.1 there to 71.6 at C, though its events mostly added code. So the owner ran
`round7-judge.sh code start plain speckit superpowers spex-lean` on 2026-12-09 (20:30 to 20:33,
5.79 USD): only the 12 Code judges of each start tree, the same Code Judge as the scores above.
Results: `code-judge/run/code-start/<tool>/scorecard.md`.

| Tool | Code, round 6 (2026-12-04) | Code at start, again (2026-12-09) | Code at C (2026-12-09) | Start to C, same day |
|:--|--:|--:|--:|--:|
| plain | 73.1 | 70.4 | 72.7 | +2.3 |
| spex-lean | 65.2 | 68.8 | 68.7 | −0.1 |
| Superpowers | 59.1 | 73.4 | 71.6 | −1.8 |
| spec-kit | 67.5 | 73.8 | 70.4 | −3.4 |

- **The same commit, judged twice, moved by −2.7 to +14.3 points.** Every input on record is the
  same: the commit (`r6-<tool>`), `metrics.json` (identical for plain and Superpowers), the six
  units of the map, the model (Sonnet 5.5), and the Code part of `rubric.yaml` and
  `agents/judge.md` since the first commit of Code Judge (`645aff3`, 2026-12-05). The run of
  2026-12-04 came a day before that commit, so its judge text is not on record. So the judge moved,
  and not by the same amount for each tool: plain led Superpowers by 14.0 Code points on 2026-12-04
  and trailed it by 3.0 on 2026-12-09.
- **The three judges of a unit agree inside a run, and the run moves as a whole.** On 2026-12-04,
  Superpowers' 12 judges gave mostly level 3, and on 2026-12-09 mostly level 4. So three judges and
  a median protect against one odd judge, not against a run that moves. The cause is not known.
- **In the total, Code weighs 25 of 75**, so the spread is −0.9 to +4.8 points of a total. With the
  Code of 2026-12-09, the round 6 totals are spex-lean 81.2, Superpowers 73.7, plain 67.1, spec-kit
  61.8 (BMAD and spex were not judged again). spex-lean leads plain by 14.1, not 12.0, and the
  verdict does not change: under 15 points, and 1.7 times the working time is over the 1.25 limit
  of "far better" too. Superpowers leads plain by 6.6 at 1.4 times the cost: plain wins.
- **Start to C, on one day:** every tool moved by 3.4 points or less. With a spread of up to 14
  points between two runs, and no measure of the spread inside one day, this says that no tool's
  code got clearly better or worse through the three changes.
- **Plain had the highest Code of round 6 (73.1), and the third of four at the start on
  2026-12-09 (70.4).** A Code gap of a few points between two tools is not a finding. In totals,
  the gap between plain and Superpowers moved by 5.6 points (−1.0 to −6.6), more than the 5 points
  of "the same outcome" in `compare`. So with one run of the judge, a gap of up to about 6 points is
  no gap.
- One run on each side, as the brief says. The spread of two Code runs on one day is not measured.

## Limits

- **One sample.** One run of each tool for each event, and one judge run of each result.
- **Each tool starts from its own tree.** The total mixes the first build and the three changes.
  The part that belongs to round 7 is the cost of each event, the seven event items, and the round
  6 items that fail now.
- **No control run.** The round does not show if one sentence about tests gives plain Claude Code
  the tests that spex-lean writes.
- **Event B ran in two sessions for each tool.** The first sessions (2026-12-07) built B and left
  it uncommitted, because the classifier refused the commits. The second sessions (2026-12-09) got
  the event text again and `commit it`, changed no code, and committed. Both count in B.
- **spec-kit's B stopped before its last check:** the Mac slept during the full test run. Every
  task's code was in, and its tests pass at the tag. spec-kit got specify, plan, tasks and
  implement in each event, never clarify or converge, as in round 6.
- **spex-lean's B commit holds the spex block in `CLAUDE.md`** that round 6 never committed. So
  round 7's judge sees it and round 6's did not.
- **The defects lists are not comparable between rounds.** Two passes of the defects part on one
  tree share only a few defects ([`../round-6/RESULTS.md`](../round-6/RESULTS.md)), and the trees
  have 1,100 to 6,300 more lines of code and tests now. spex-lean's 1 P1 and 14 P2 against 0 and 6 in round 6 is no
  proof that its events added defects.

## How the scores were made

- The result files (`code-judge/<tool>.yaml`) give the tag `r7-<tool>-C`, the install, the start,
  the health address, the test command and the cost of the events. spec-kit's install is
  `uv sync --all-packages` (approved by the owner on 2026-12-09); round 6's judge used `uv sync`,
  which cost spec-kit 3 of the 15 points of the runs line.
- [`tools/round7-judge.sh`](../../tools/round7-judge.sh) `score <tool>…` built the images and ran
  one headless judge session for each tool, in `~/.cache/spex-bench/round-7/judge/`, with its own
  compose project (`cj7<tool>`) and port.
- **Superpowers was scored alone** (2026-12-09, 65 min, 13.43 USD). **plain, spex-lean and
  spec-kit were scored at the same time** (14:29 to 17:21). From 14:44 the Podman API stopped
  answering (`gvproxy.log`: `couldn't reestablish ssh tunnel on path: /run/podman/podman.sock`,
  until 16:45). Testers that could not reach Docker wrote "could not check" as a failed item:
  - spex-lean's testers 2 and 3 failed S1, S7, S9 and S10, which tester 1 had passed (total
    79.9). On the owner's word their two files and their evidence went to
    `code-judge/run/spex-lean/discarded/`, and `round7-judge.sh resume spex-lean` ran a new tester
    2 alone. It passed all four and agreed with tester 1 on every item, so no third tester ran
    (total 81.6).
  - plain's tester 1 (S7) and spec-kit's tester 1 (S9) had the same kind of fail. Their tester 2
    passed the item, and the third tester passed it too.
  - The testers also opened their own ssh tunnels into the Podman VM and used the same `/tmp`
    folder names across scores. The lid of the Mac closed once (15:45, about 1 min of sleep).
- **Judge cost:** Superpowers 13.43 USD, plain 18.80, spec-kit 22.03, spex-lean 13.44 + 6.74 for
  the new tester 2. The three scores that ran together cost more because their testers spent time
  on the Docker outage.
- Code Judge gets two fixes from this round (not made yet): an item that a tester cannot check
  because of the machine counts as not checked, not as failed; and each tester gets its own
  scratch folder.
