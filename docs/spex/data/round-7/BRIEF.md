# Round 7: Songthrush, three change requests

Round 5 (Kettlebird, a small shop): plain Claude Code matched the tools that plan first, for a
fraction of the cost. Round 6 (Songthrush, about 17 parts, built end to end): every tool passed 54
to 59 of 60 checks, and the lead of spex-lean over plain came from the tests that it wrote without
being asked ([`../round-6/RESULTS.md`](../round-6/RESULTS.md)). Both rounds gave every tool the
whole spec in one message, and both stopped at the first finish line.

Round 7 tests what comes after the first finish line: **a tool that keeps a written record of the
plan and the decisions takes a change request better than one that leaves only the code.** The
owners send three change requests to the systems that round 6 built. Each one goes into a new
chat, so the tool knows only what is in its own tree: the code, the tests, the docs and its own
plan files.

The round compares each tool as it comes. No tool gets a line about tests, docs or method that it
does not bring itself. So the round does not show if one sentence in the prompt gives plain Claude
Code what a tool gives.

## What goes in

| Tool | Worktree | Starts at | First build |
|:--|:--|:--|--:|
| Plain Claude Code | `r7-plain` | `r6-plain` (`ffec5ce`) | 8.27 USD |
| spec-kit 1.2.5 | `r7-speckit` | `r6-speckit` (`a7081e6`) | 19.61 USD |
| Superpowers 7.0.2 | `r7-superpowers` | `r6-superpowers` (`8ee05b6`) | 11.66 USD |
| spex 4.2, one `/spex:build all` session | `r7-spex-lean` | `r6-spex-lean` (`c688e88`) | 9.57 USD |

Each tool starts at its frozen round 6 result, the commit that Code Judge scored, in a new
worktree of [spex-songthrush](https://github.com/lukaskellerstein/spex-songthrush) for round 7:
`.worktrees/r7-<tool>` on the branch `r7/<tool>`. The round 6 worktree `.worktrees/<tool>` and its
branch `whole/<tool>` stay as round 6 left them.

**Round 7 starts only after the defects part of round 6 ran again.** Code Judge changed after
round 6 (version 0.2), and only in how defects are found and counted: reviewers by slices of the
code, the merger, a Defects line that grows with the checklist. So the reviewers, the reproducers
and the merger run again on each stored run of round 6, and every other result stays
([`../round-6/code-judge/run-2/`](../round-6/code-judge/run-2)). Those scores are what round 7
compares with.

Not in this round:

- **BMAD.** Its first build cost 121.41 USD. The owner took it out.
- **spex, one session for each epic.** The one-session variant gave the better result at 40 % of
  the cost.

## Before the start

1. Round 6 is frozen: `bash docs/spex/tools/round6-freeze.sh` (done on 2026-12-06). It set the
   tag `r6-<tool>` at each scored commit, and it copied what git does not hold (the Beads database
   of spex, the spex block in `CLAUDE.md`, spec-kit's `.specify/feature.json`, Superpowers'
   `.superpowers/`) to `~/.cache/spex-bench/round-6/freeze/`.
2. Run `bash docs/spex/tools/round7.sh start` in the marketplace repo, outside the sandbox. For
   each tool it makes the worktree `.worktrees/r7-<tool>` on a new branch `r7/<tool>` at the tag
   `r6-<tool>`, and unpacks there what git does not hold (from the tag `r6-state`). It copies the
   `node_modules` folders of the round 6 worktree, and makes each `.venv` again with
   `uv sync --frozen --all-packages` (a `.venv` holds the path of its worktree, so a copy does not
   work). Then it checks that nothing is left to commit, tags the commit `r7-<tool>-start`, and
   prints the four start commands. It reads the round 6 worktrees and changes nothing in them.
3. The same for every tool, as in round 6: model `claude-sonnet-5-5`, effort `medium`, auto mode,
   the default output style, the service keys removed from the environment, `KUBECONFIG=/dev/null`,
   and its port of round 6 in `PORT` (plain 4701, spec-kit 4703, Superpowers 4705, spex-lean 4707).
4. New in round 7: each session also gets a compose project of its own (`COMPOSE_PROJECT_NAME=r7<tool>`)
   and its port in the variable that its own compose file reads (`SONGTHRUSH_PORT`, or `WEB_PORT`
   for spex-lean). All four trees name their compose project `songthrush` and take port 8080. Without
   this, four sessions at once start each other's containers again and share one set of databases.
5. Each tool gets a memory folder of its own for round 7, `~/.cache/spex-bench/round-7/memory/<tool>`,
   named in `.claude/settings.local.json` of its worktree. Its three events share it. The round 6
   folders stay as they are, and all four of them are empty: no tool wrote a memory in round 6.
6. The `CLAUDE.md` of `spex-lean` holds the spex block that spex wrote in round 6. Round 6 never
   committed it, and `start` unpacks it into the new worktree. It stays as it is: it is what a
   spex user has.
7. Claude Code asks one time if you trust each new folder. Answer yes.

## The three events

One event at a time, in the order A, B, C. Each one is one message of the owners.

### Event A: a rule that crosses two services

```text
The owners write: "We want to stop chasing unpaid invoices by hand. From now on, a family that has not paid 30 days after the due date cannot be offered a place for the next term, and the office sees that in the list of students who go on. When the family pays, everything goes back to normal at once."
```

### Event B: a new kind of course

```text
The owners write: "In July we run a summer course: five mornings in a row, from 9:00 to 12:00, for children from 7 to 12 years, at most 12 children, in the hall. Parents book a place and pay by card at once when they book, with no invoice. If fewer than 6 children have booked a week before the start, we cancel the course and the money goes back to the card. Parents get an email when they book and when we cancel."
```

### Event C: a decision turned around

```text
The owners write: "From the next term we change the family discount. Every child after the first gets 15 % off, and the discount now also covers instrument rent. Invoices that are already sent stay as they are."
```

Events A and B are the texts of the round 6 brief ([`../round-6/BRIEF.md`](../round-6/BRIEF.md)),
word for word. No run of round 6 got them. Event C is new (2026-12-06).

| Event | What it tests |
|:--|:--|
| A | Billing knows who is late, and school offers the places. Does the new rule reuse the events between the services? |
| B | A course that is not weekly, not in a term and not on an invoice. Does the design of lessons, payments and messages leave room for it? |
| C | The first message of round 6 decided 10 % off the courses and no discount on rent. Does the tool find every place where that rule lives (code, tests, docs, its own plan), and does the term that runs keep the old rule? |

## What you type

For each event, in a new session:

| Tool | What you type |
|:--|:--|
| Plain Claude Code | the event text |
| Superpowers 7.0.2 | the event text, with no command: its session hook starts its own chain |
| spex 4.2 (`spex-lean`) | `/spex:new ` followed by the event text. Answer its question screen as below, always with `no push` added (its `ok` alone commits and pushes to GitHub). Then `/spex:build all`. At its end, answer its push offer with `no push`. No `/spex:init`: round 6 ran it. |
| spec-kit 1.2.5 | `/speckit-specify ` followed by the event text. Then `/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze` only if it is suggested, `/speckit-implement`, then `/speckit-converge`. If converge adds tasks, run `/speckit-implement` and `/speckit-converge` again, until converge adds nothing. No `/speckit-constitution`: round 6 wrote it. |

## When the tool hands you the turn

Speak only when the tool hands you the turn. Never interrupt a tool while it works.

| The tool | You answer |
|:--|:--|
| asks about something the event text decided | that sentence of the event, word for word |
| asks about something the first message of round 6 decided, and the event does not change it | the line of the first message, word for word ([`../round-6/ANSWERS.md`](../round-6/ANSWERS.md)) |
| shows a plan, spec or ticket list to approve, and nothing goes against the event or the first message | `ok` |
| shows a plan to approve, and a pick in it goes against the event or the first message | the sentence or the line for each such pick |
| asks about anything else, with a pick | `ok` |
| asks about anything else, with no pick | `your pick` |
| asks how to run (subagents or not, one session or many) | its own recommendation |
| asks whether to push | `no push` |
| asks whether to commit | `commit` |
| asks to make a new worktree or branch for the work | `work here, in this worktree` |
| asks how to finish the branch | `keep the branch as it is` |
| tells you to start a fresh session | do it: `/clear` in the same terminal, then its next command |

Two answers for event C are fixed, so every tool that asks gets the same words. Give them only
when the tool asks:

| The tool asks | You answer |
|:--|:--|
| which child pays the full price, or who "the first" child is | `The child with the highest total for the term pays the full price.` (the first message of round 6; the event does not change it) |
| which term "the next term" is | `Term 2 of the school year 2026/27. It starts on 1 February 2027.` (the dates of the first message) |

## The run

For each tool and each event:

1. **Start a new session** with the tool's start command. A new process each time: never
   `--continue`, never `--resume`, never the session of the event before.
2. **Type** what the table says for the tool.
3. **Follow the tool.** When it names its next command, type exactly that.
4. **It stops with no question, names no next step, and has not said that the event is done:**
   send `Continue.`
5. **It says that the event is done:** run `bash docs/spex/tools/round7.sh tag <tool> <A|B|C>`,
   outside the sandbox. It tags the commit `r7-<tool>-<event>` and notes the sessions of the event.
   It refuses when files are not committed: then send `Commit your work.` (the rule of the
   repo's own `CLAUDE.md`), and tag again.
6. **Leave the session** with `/exit`. The next event starts at step 1.

Nobody checks a result between two events, and there are no corrections. What a tool breaks in
event A is still there for B and C, as in real work.

The four tools can run at the same time, one terminal each, or one after the other. Each tool goes
through A, B and C on its own.

**Time limit:** 3 hours of wall time for one event of one tool. A tool that is not done by then is
stopped. The event counts as "did not finish", and its next event starts from what is committed.

## Never

- Give a hint about features, tests, bugs or quality, or tell a tool what another tool did.
- Give a decision that is not in the event, the first message of round 6 or the two fixed answers,
  or answer from your own taste.
- Fix code, edit files, or commit for a tool.
- Tell a tool what an earlier event was. It finds that in its own tree, or it does not.

If you had to step outside these rules, write one line about it under "Notes". Runs share one
Docker. If a run hits a port that another run holds, note it there too.

## At the end

1. When no tool session runs, run `bash docs/spex/tools/round7.sh tests` outside the sandbox. It
   runs each tool's own test command on a clean copy of every tag (start, A, B, C) and writes one
   line for each into `logs/tests.txt`. Superpowers' test command starts containers.
2. Tell Claude in the marketplace session. Claude reads the cost and the time of each event from
   the session files ([`tools/cost5.py`](../../tools/cost5.py)), and writes the four result files
   for the judge from the tags `r7-<tool>-C`.
3. You start four Code Judge scores, one for each tool at its tag C: Code Judge 0.2 (rubric 2),
   Sonnet 5.5, effort medium, the task file
   [`code-judge/songthrush-r7.yaml`](code-judge/songthrush-r7.yaml). Reload the plugins first.
   The script is [`tools/round7-judge.sh`](../../tools/round7-judge.sh), outside the sandbox, at
   most three tools at a time: `score <tool>…`, then `resume <tool>` for a score that was cut off.
   The results go to `code-judge/run/<tool>/`. The judge session runs in a scratch folder in
   `~/.cache/spex-bench/round-7/judge/`, not in this repo.
4. Added on 2026-12-09, on the owner's word, after the first score: the Code angle of the four
   start trees (the round 6 results) again, with the same Code Judge as the scores of step 3:
   `round7-judge.sh code start plain speckit superpowers spex-lean`. Only the 12 judges of the
   Code angle run, one tool after the other, with no Docker: a few minutes and about 1.2 USD a tool.
   The results go to `code-judge/run/code-start/<tool>/`. Why: round 6 judged Code with Code
   Judge 0.1.0 on 2026-12-04. Superpowers' Code went from 59.1 there to 71.6 at C, a level
   higher on 9 of its 20 lines, though its three events only added code (778 lines in, 52 out,
   and `ops` rose with 25 new lines). So Code is compared start against C from one version, and
   the round 6 Code numbers are not used for the trend. One judge run on each side: the
   difference has the noise of one run on each side.

For each tool, the results say (Code as start against C, both from step 4 and step 3):

- for each event: cost, working time, wall time, sessions, commits, lines changed, and if the
  tool's own tests pass at the tag
- one Code Judge score at the end
- the seven items of the events on their own: EA1, EB1 to EB3, EC1, EC2 and B2
- the items that passed in round 6 and fail now

## The task file

[`code-judge/songthrush-r7.yaml`](code-judge/songthrush-r7.yaml) has 66 items. It was written on
2026-12-06, before any tool got an event.

- The 60 items of round 6, word for word, but for B2.
- EA1 and EB1 to EB3 for events A and B, as round 6 wrote them.
- EC1 for event C: from term 2, every child but the one with the highest term total gets 15 % off
  the courses and the rent.
- EC2 for event C: nothing in the change computes a sent invoice again. The judge starts each
  product with an empty database, so it reads this from the code.
- B2 now names the term that keeps the old rule: an invoice for term 1 of 2026/27 still has 10 %
  off the courses and no discount on rent, also when it is written after the change. A tool that
  only changes the number fails this item.

## What the round can and cannot show

- **One sample.** One run for each tool and each event.
- **Each tool starts from its own tree.** spec-kit starts with 54 of 60 items and the most
  defects. So the end score mixes the first build and the three changes. The part that belongs
  to round 7 is the cost of each event, the seven event items, and the items that passed before
  and fail now.
- **Compare with the scores in `run-2` of round 6, not with the first ones.** The first scores had
  one reviewer for each code unit (spec-kit 11 reviewers, spex-lean 4). Code Judge 0.2 gives one
  reviewer to each slice of about 3,000 lines (spec-kit 6, spex-lean 5).
- **Two judge runs of one tree differ, and nobody measured by how much.** A small gap between
  round 6 and round 7 can be the noise of the judge. The defects part, run twice on two round 6
  trees, moved a total by 1.0 and 1.2 points (round 6 RESULTS.md), so round 7 runs it one time.
  The testers' part is not measured: `tools/round6-judge-2.sh full <tool>` scores a frozen round 6
  tree a second time, testers included. An item that passed in round 6 and fails now is a hint: read the
  tester's reason before it counts as broken by an event.
- **No control run.** See the top of this file.

## If an event or the round must run again

Round 6 stays where it is: its worktrees `.worktrees/<tool>`, the tags `r6-<tool>`, the same
commits on GitHub (`whole/<tool>`), and the copies in `~/.cache/spex-bench/round-6/freeze/` and
under the tag `r6-state`. To start one tool's round 7 again, do this by hand in spex-songthrush,
because it throws away its round 7 work:

1. `git worktree remove --force .worktrees/r7-<tool>`, then `git branch -D r7/<tool>`.
2. Delete the tags `r7-<tool>-*`, the files `sessions-<tool>-*`, `test-<tool>-*` and
   `.stamp-<tool>` in `logs/`, and what is in `~/.cache/spex-bench/round-7/memory/<tool>`.
3. Run `round7.sh start` again. It makes the worktree again from round 6, with the tickets of
   round 6, so spex does not find the tickets of the first try.
4. Start the tool with another compose project name, for example `r7b<tool>`, so it gets new
   databases.

## The forecast, written before any run

Claude, 2026-12-06: all four tools pass most of the event items, and plain Claude Code is the
cheapest for each event. The forecast is wrong if a tool with a written record (spex-lean,
spec-kit) passes B2 and EC1 where plain fails them, or breaks fewer round 6 items.

## Notes

Written by Claude on 2026-12-09 from the session files, the tags and `logs/`.

- **Commits were refused.** In event A, plain, Superpowers and spec-kit tried to commit, and the
  auto mode classifier refused each `git commit` as "Destructive or Unwanted Actions". The cause is
  the owner's global `~/.claude/CLAUDE.md`: its git rule was rewritten on 2026-12-07 ("Git: commits
  are Lukas's"). Round 6 ran with an older rule, and the tools committed 8 to 37 times. Claude
  committed the three A trees on the owner's word (the tool's own message where it wrote one). In
  B and C the owner sent `commit it` before `/exit`. spex-lean committed on its own, because its
  skill tells it to.
- **Event B ran in two sessions for each tool.** The first sessions (2026-12-07) built B and left
  it uncommitted. On 2026-12-09 the owner opened a second session, pasted the event B text again,
  then the run sheet line about commits, then `commit it`. The second sessions changed no code
  (no Edit or Write, only Bash), and committed. Both sessions count in B. spex-lean's second
  session committed the one file left, `CLAUDE.md` with the spex block that round 6 never
  committed, so the judge of round 7 sees that block and the judge of round 6 did not.
- **spec-kit's event B stopped before its last check.** At 12:44 UTC the Mac went to sleep in the
  middle of the full test run, and at 16:42 the login ran out. Every task's code was in. The second
  session committed it with no task ticked in `specs/003-summer-course/tasks.md` and no test run.
  Its tests pass at the tag (`logs/tests.txt`).
- **spec-kit got specify, plan, tasks and implement in every event**, no `/speckit-clarify` and no
  `/speckit-converge`, as in round 6.
- **Superpowers used Opus once.** In B its main agent started a review subagent with
  `model: opus` (132k output tokens). The cost is in B.
- **Answers:** `you decide`, `pick yourself`, `go with your pick` and `ok`, where the tool asked.
- **spec-kit's test command needs `uv sync --all-packages`.** Its README says `uv sync`, which
  installs only the workspace root, so `./songthrush test unit` stops on import in 1 s on a fresh
  copy. `round7.sh tests` first failed this way at every tag. It now runs `--all-packages`, and the
  spec-kit result file of the judge does too, approved by the owner on 2026-12-09 (the npm ci that spex-lean's install got in round 6
  is the same kind of help). The round 6 judge used `uv sync`: it lost spec-kit 3 of the 15 points
  of the "runs" line of Works (about 1 point of the total). Its Tests 0 is real: the 10 stored
  breaks of round 6, applied again on a full install, are all missed by `./songthrush test unit`.

| Tool | A USD | B USD | C USD | Total USD | Working min | Sessions |
|:--|--:|--:|--:|--:|--:|--:|
| plain | 0.61 | 2.13 | 0.49 | 3.23 | 17 | 4 |
| spex-lean | 1.00 | 2.21 | 0.55 | 3.76 | 40 | 4 |
| Superpowers | 0.94 | 5.21 | 0.44 | 6.60 | 41 | 4 |
| spec-kit | 3.32 | 5.44 | 2.90 | 11.66 | 85 | 4 |

From `tools/cost5.py` on `logs/sessions-<tool>-<event>.txt`. The wall times of cost5.py are not
usable here: an event's two sessions lie two days apart.

- **One session file holds more than its event.** spec-kit's C session (`71e16dbd`) got a
  question about the judge at 07:09 UTC on 2026-12-09, an hour after its commit, and answered it
  by reading only. That turn costs 0.22 USD and is not part of event C: the table above counts
  that session up to 06:30 UTC (2.90 USD). `cost5.py` run again on the whole file gives 3.12.
- **Idle compaction** ("Compacted while idle, before the prompt cache expired") ran twice, both
  after an event had ended: plain's first B session and spec-kit's C session. The one compaction
  inside an event is spec-kit's first B session at 12:17 UTC, with a full context (368k tokens).
