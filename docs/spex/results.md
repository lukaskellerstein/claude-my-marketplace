# spex, plain Claude Code and the other tools: what we measured

Ways to build the same small web store with Claude Code, measured on 2026-12-01 and
2026-12-02. This file has every number, the method and its limits. The raw records are in
[`data/`](data/), and the scripts that took the measurements are in [`tools/`](tools/).

## 1. The question and the rule

spex was built to replace GitHub's spec-kit. Every tool here is held to one rule:

> It must be cheaper and faster at the same quality, or far better at more cost.

## 2. What counts as a comparison

A planning tool is for planning. So a run counts only when the tool got **the whole idea**
and took it **to the end**:

- It got only `IDEA.md` and one line of technology, and planned the work its own way: specs,
  user stories, epics, tickets, or no written plan at all.
- It got the same two owner events at the same points, and the same stop rule.
- The owners answered only what the tool asked or showed them.
- It reached the end: the whole store built, and the tool said it was done.

A run that stopped halfway is not compared. A run that started from a plan someone else made
is not compared either, because it skipped the part the tool is for. Rounds 1 and 2 were such
runs; they are kept as a record in [section 8](#8-record-the-slice-runs-rounds-1-and-2).

| Tool | Ran the whole idea to the end? |
|:--|:--|
| Plain Claude Code | yes (round 3) |
| Beads | yes (round 3) |
| spex 4.0 | yes (round 4) |
| BMAD, full method | started, did not finish: 1 of 6 epics |
| spec-kit, OpenSpec, Superpowers, GSD Core, BMAD small flow | no: only slices of a plan that spex had made |

So today there are **three comparable results**: plain, Beads and spex 4.0. A fourth run,
plain with the owners' decisions written into its prompt, had a different input and is shown
as a reference.

## 3. The method

**The project.** Kettlebird, a family tea shop. Its whole brief is a 27-line `IDEA.md`: a
store with teas grouped by kind, a basket, checkout with online payment and an order
email, no customer accounts, a back office for two owners, and later three pack sizes. It
says "we do not know which technology to use" and "two people must be able to run it". The
test repo is `spex-ecommerce` (private).

**The bench.**

- Every session ran headless: `claude -p --output-format json --permission-mode auto`,
  through one driver script ([`tools/spexrun.sh`](tools/spexrun.sh)).
- One model everywhere: Claude Opus 5.5, at the default effort, in every session and every
  subagent.
- One git worktree per tool, made from the same commit, with its own memory folder.
- A driver agent played the owners. It answered with fixed answers, took the tool's own pick
  (`ok`) for anything else, and logged every message word for word.
- Session 1: "Build the whole Kettlebird store described in IDEA.md." plus the technology
  line (TypeScript on Node with SQLite). Later sessions: the tool's normal entry, for example
  "Continue. Build the next part." for plain and Beads, and `/spex:build` for spex 4.0.
- Two owner events, the same for all. Session 5: the basket must stay until the order is
  placed. Session 8: shipping is free above 1 000 Kč.
- Stop: the tool says it is done after the second event, or 25 sessions, or its cost cap.
- Cost is the CLI's `total_cost_usd` of each session. It is cumulative, so the last call of
  a session counts. [`tools/cost.py`](tools/cost.py) splits it into tokens and subagents.
  Time is the sum of the sessions' `duration_ms`.

**The owners' answers.** The owners had seven decisions ready, and gave each one only when a
tool asked for it or showed a pick against it: Czechia and CZK; 99 CZK flat shipping; a fake
offline payment provider behind one interface; order emails as files in an outbox folder;
two owner accounts that set their passwords on the first setup; sizes 50, 100 and 250 g; no
hosting.

**Quality checks.**

| Check | What it is |
|:--|:--|
| Blind review | One reviewer agent per result, on a copy with every tool file removed and a letter for a name. It may install and run the app. Five scores from 1 to 5, and defects as P1 (serious) to P3 (minor) |
| Code Judge 0.1 | A score from 0 to 100. A script runs the app and plants 10 breaks to see if the tests notice; agents judge a blind copy; testers walk a 30-item checklist in a browser |

**Limits. Read these before you quote a number.**

- One sample per tool. A second run can move a score by a point or two and a cost by a few
  dollars.
- One small project. Nothing here is measured on a large one.
- A driver agent played the owners, with fixed answers. Real owners talk back.
- Code Judge 0.1 has not passed its own selftest, and its weights are a first guess. So far
  it scored only the round 4 results.
- Tool versions of late 2026: Beads 1.3.4, BMAD 7.1.0.
- The machine's own rules reached the nested sessions: the sandbox, auto mode, and a global
  "never commit unless asked" rule.

## 4. How each tool planned

| Tool | What it planned before the code | How it found the next work |
|:--|:--|:--|
| Plain | no plan file; built all of `IDEA.md` in session 1 | checked `IDEA.md` line by line against the code |
| Beads | 1 epic with 13 child tickets, from `IDEA.md`; 28 tickets at the end | the next ready ticket, including tickets it filed itself |
| spex 4.0 | one screen (3 questions, 11 picks), then 5 spec files, 5 epics, 27 tasks | the next ready epic, one epic per session |
| BMAD, full method | a PRD with 20 open questions (it asked none), an architecture spine, 6 epics, 3 stories for epic 1 | one fresh agent per story |
| Plain + decisions (reference) | no plan file; a "Not built yet" list in its README | the first item of that list |

## 5. The comparison: the whole store

| | Plain | Beads | spex 4.0 | Plain + decisions (reference) |
|:--|:--|:--|:--|:--|
| Round | 3 | 3 | 4 | 4 |
| Cost | **14.22 USD** | 36.61 USD | 38.67 USD (setup 0.55) | 19.96 USD |
| Time | **40 min** | 95 min | 98 min | about 58 min |
| Sessions | 5 | 12 | 11 | 6 |
| Subagents | 0 | 0 | 0 | 1 |
| Ended by | done | done | done | its 20 USD cap, after all asked work |

**Blind review** (the same reviewer prompt for all; r3-B = plain, r3-A = Beads, r4-D = spex
4.0, r4-C = plain + decisions):

| | Plain | Beads | spex 4.0 | Plain + decisions (reference) |
|:--|:--|:--|:--|:--|
| Works | 5 | 5 | 5 | 5 |
| Fit to the owners' decisions | 2 | 3 | 5 | 5 |
| Code readability | 5 | 5 | 4 | 5 |
| Tests (count) | 4 (57) | 5 (105) | 5 (189) | 5 (72) |
| Docs for the owners | 3 | 4 | 5 | 5 |
| **Total of 25** | **19** | **22** | **24** | **25** |
| P1 · P2 | 0 · 4 | 0 · 2 | 0 · 1 | 0 · 0 |
| src · test lines | 3 835 · 1 096 | 5 381 · 2 561 | 3 331 · 4 452 | 5 014 · 1 269 |

**Code Judge 0.1** (task mode; a checklist of 30 items from `IDEA.md`, the seven decisions
and the two events, written before any tester walked a result). Plain and Beads of round 3
are not scored yet.

| | spex 4.0 | Plain + decisions (reference) |
|:--|:--|:--|
| **Total of 100** | **80.3** | **70.8** |
| Works | 80 | 81 |
| · checklist items passed | 30 of 30 | 28 of 30 |
| · defects shown by a second agent | 4 P2 | 1 P1, 1 P2 |
| Code | 75 | 75 |
| Tests: planted breaks caught | 90 (9 of 10) | 40 (4 of 10) |
| Docs (shown, not counted) | 81.3 | 68.8 |
| Code lines | 2 675 | 4 466 |
| Cost of the score | 17.86 USD | 16.98 USD |

**Did not finish:** BMAD's full method ran PRD, architecture and epics with no stop in one
headless session, built stories 1.1 to 1.3 of epic 1 (no basket, checkout, payment, email or
back office), and was stopped by the owner at about 95 USD and 3 h 22 min, with 18 subagents.
It never got the two owner events. All this says is that the whole store would have cost more
than 95 USD. Since then the driver passes `--max-budget-usd` on every call.

**What happened inside the runs.**

- **Nobody asked, except spex.** Plain, Beads and BMAD asked no question about money, outside
  services or accounts. Plain and Beads picked EUR, a real payment provider, a real mail server
  and no outbox. BMAD wrote 20 open questions into its PRD and asked none of them.
- **spex 4.0's screen** showed 11 picks before any code. Two went against the owners'
  decisions (EUR as the start currency, shipping 0), and the owners corrected them. It asked
  about payment and mail and picked local fakes by itself.
- **Work nobody asked for.** "Continue. Build the next part." makes a tool invent the next
  part. Beads filed and built its own follow-up tickets (legal pages, refunds, tracking):
  about 29 of its 36.61 USD. Plain asked first: in session 3 it proposed "cancel and refund a
  paid order" with its pick yes, the owners' rule took the pick, and it built it (3.43 USD); in
  session 5 it said nothing was left and only offered extras. Plain + decisions took the extras
  from its own "Not built yet" list: about 5.67 USD. spex 4.0 built nothing unasked and parked
  3 small tickets for the owners.
- **spex 4.0's cost by step:** the split screen 2.24 USD, 8 epic builds 33.08 USD (one session
  per epic, each reading the code again), two event screens 2.80 USD.
- **The decisions moved fit more than any tool.** Plain's fit went from 2 to 5 when the seven
  decisions were in its first prompt. spex 4.0 reached 5 by asking and showing its picks.
- **Code Judge saw what the review missed.** The review put plain + decisions 1 point ahead.
  Code Judge put spex 4.0 9.5 points ahead: its tests caught 9 of 10 planted breaks against 4
  of 10, it passed all 30 items, and its code was 40% smaller. Code Judge's own rule (a gap
  under 15 points goes to the cheaper and faster result) still picks plain + decisions.

## 6. Findings from the comparable runs

1. **Plain was the cheapest and fastest whole build:** 14.22 USD and 40 minutes, against about
   37 to 39 USD and 95 minutes for Beads and spex 4.0.
2. **Quality rose with the plan, and so did the cost.** Blind review: plain 19, Beads 22,
   spex 4.0 24 of 25. Beads and spex 4.0 cost 2.6 and 2.7 times plain.
3. **Most of plain's gap was missing decisions, not missing planning.** With the decisions in
   its prompt, plain scored 25 of 25 for 19.96 USD. spex 4.0 got the same fit by asking, and
   better tests, for 38.67 USD.
4. **A ticket list without a scope invents work.** Beads spent about 29 of 36.61 USD on its own
   follow-ups.
5. **By the rule, no tool beat plain on this project.** spex 4.0 is better, but not far better,
   at about twice the cost of plain with a written list of decisions.

## 7. What is not compared yet

- **spec-kit, OpenSpec, Superpowers, GSD Core** never ran on the whole idea. There is no
  comparable result for them.
- **BMAD** started the whole idea with its full method and did not finish.
- **Plain and Beads of round 3** have no Code Judge score yet (about 18 USD each).
- **A large project**: everything here fits in one or a few sessions, which is the worst case
  for planning.

## 8. Record: the slice runs (rounds 1 and 2)

Not a comparison. Every tool got one or two slices of the store (spec 001, the catalog; spec
002, the basket) as written notes that **spex** had made from `IDEA.md`. So no tool planned
the work its own way, and no run reached the whole store. The numbers are kept because they
cost money and say something about spex 3 and about the bench, not about which tool is better.

| Round | Tool | Slices built | Cost | Time |
|:--|:--|:--|:--|:--|
| 1 | spex 3.1.0 / 3.2.0 | 001, 002 | 31.12 + 16.47 USD | about 135 min |
| 1 | spec-kit 1.2.5 | 001, 002 | 15.88 + 10.50 USD | about 76 min |
| 1 | BMAD 7.1.0, small flow | 001, 002 | 3.83 + 4.10 USD | about 20 min |
| 2 | Plain | 001, 002, 003 | 4.11 + 4.18 + 3.79 USD | about 35 min |
| 2 | Beads 1.3.4 | 001, 002, 003 | 4.00 + 4.57 + 4.47 USD | about 38 min |
| 2 | OpenSpec 2.2.0 | 001, 002 | 10.91 + 10.09 USD | 55 min |
| 2 | Superpowers 7.0.2 | 001, 002 | 12.59 + 10.44 USD | 70 min |
| 2 | GSD Core 1.24.0 | none: research and plans only, stopped | 45.76 USD | about 1 h 45 min |

Blind reviews of the slices are in [`data/round-2/reviews.md`](data/round-2/reviews.md) and
[`data/agent-reports/`](data/agent-reports/).

**What the slices still tell.**

- **About spex 3's own cost.** On spec 001, spex 3.1.0 started 31 subagents. The build itself
  cost 9 to 10 USD in every variant we tried; the rest was process. Each fresh agent starts with
  about 58k tokens written to the cache at the full price. Review and close took 36% of the
  cost, and three YAML plan files about 6 USD. The separate test writers (about 1.3 USD per
  spec) bought nothing measurable: developers who wrote their own tests caught the same 12 of 12
  planted breaks. The goal "save tokens" counted context bytes, not dollars; with prompt caching
  a re-read costs about 1/19 of a write.
- **About the bench.** In round 2, plain saved a rule (a 2-hour basket, for EU cookie consent)
  to Claude Code's auto-memory. That folder is shared by every worktree of a repo, so three other
  tools read it and copied the rule. From round 3 each tool had its own memory folder. A pending
  wakeup kept one headless session alive for 28 idle minutes; the driver now disallows
  `ScheduleWakeup`.

## 9. The data

| Folder | What is in it |
|:--|:--|
| [`data/round-3/`](data/round-3/) | whole store: the brief, `plain/`, `beads/`, `bmad/` (logs and one JSON per call), the tools' memory folders, the reviewer's checks |
| [`data/round-4/`](data/round-4/) | whole store: the brief, `spex4/` (with its first screen), `plain2/`, the memory folders, `code-judge/` (task file, result files, scorecards, `compare.md`) |
| [`data/round-1/`](data/round-1/), [`data/round-2/`](data/round-2/) | the slice runs of section 8 |
| [`data/agent-reports/`](data/agent-reports/) | the brief and final report of all 31 subagents of the measuring session: blind reviews, drivers, outcome tests |
| [`data/design-history/`](data/design-history/) | four design answers about spex 2 and 3, 5 to 17 November |

Each `LOG.md` names the session ids of its runs. Blind letters of the whole-store reviews:
r3-A = Beads, r3-B = plain, r4-C = plain + decisions, r4-D = spex 4.0.

**Branches of the test repo, whole store:** plain `plain-full` (`75ac5d2`), Beads `beads-full`
(`0dcc644`), BMAD `bmad-full` (`9a3d334`), spex 4.0 `spex4-full` (`7e90c01`), plain + decisions
`plain2-full` (`8a719d9`). The slice runs are on `<tool>/001-store-catalog`,
`<tool>/002-basket` and the `run/2026-12-01-spex-3.*` branches.
