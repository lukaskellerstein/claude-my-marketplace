---
title: 'A music school, six builds: where planning finally paid'
description: 'On a small tea shop, plain Claude Code matched every planning tool at a fraction of the cost. So I wrote a music school seven times the size — four services, NATS, 17 parts that depend on each other — and had five tools build it. The best result came from planning, but only after I stopped splitting the build into sessions: the same plugin went from 23.93 USD to 9.57 USD and scored higher.'
pubDate: '2026-12-05T11:00:00Z'
tags: ['ai', 'claude-code', 'tooling']
---

The [first post](/blog/nine-ways-to-build-one-tea-shop/) ended with a guess. On a tea shop
small enough to build in one sitting, plain Claude Code was the floor, and every tool that
plans first cost two to six times as much for a result that was better but not better enough.
My guess was that this flips on a build no session can hold — where a wrong early decision,
a boundary that drifts or work nobody asked for gets more expensive with every part.

A guess is what got me a month of a plugin nobody needed. So this time I wrote the claim down
first, in the README of a new test project, and then measured it:

> On a larger system, a tool that thinks and plans ahead builds a better result than a tool
> that starts to code at once.

## Songthrush

Songthrush is a fictional private music school in Brno: about 280 students, 22 teachers,
11 rooms in two buildings, run today with spreadsheets, a paper attendance book in every room
and invoices written by hand. Its [`IDEA.md`](https://github.com/lukaskellerstein/spex-songthrush/blob/main/IDEA.md)
is about 1,700 words from the director and the office, in plain language, with no technology.

| | Kettlebird (the tea shop) | Songthrush |
|:--|:--|:--|
| The idea | about 230 words | about 1,700 words |
| Parts | 3 | about 17, most depending on each other |
| Users | customers and 2 owners | parents, teachers, the office, the director |
| Rules | a basket, stock, shipping | timetable clashes, make-up lessons, family discounts, part terms, payment matching, teachers' pay |
| Code built | 800 to 2,900 lines | 8,500 to 48,000 lines |

The parts form one chain of data: the school calendar feeds single lessons, lessons feed
attendance, a cancelled lesson becomes a make-up right or money back, money back changes the
invoice, invoices are matched against a weekly bank statement, and teachers are paid from the
lessons they actually taught. Get the calendar or the lesson model wrong early, and every part
after it inherits the mistake.

## One architecture for everyone

In the tea shop rounds, half the quality gap was which stack a tool happened to pick. I wanted
the process measured, not the guess, so the owners' whole answer sheet — ten decisions — went
into every tool's first message:

```text
          parents (CZ + EN)   teachers   office + director
                       \         |          /
                        Web UI: React + TypeScript
                                 |
                              Gateway
              /            |            |           \
         identity       school       billing      messages     ← FastAPI, Python
            |              |            |             |
        Postgres       Postgres     Postgres      Postgres     ← one database each
                           \            |            /
                            ---------- NATS ----------         ← events between services

   card payment: a local fake   ·   email + SMS: files in an outbox   ·   bank statement: CSV
   Docker Compose to run it all · Kubernetes files to deploy it (nothing is deployed)
```

The other decisions are the money rules: a second-child discount of 10 %, part terms priced
per lesson left, money back rounded down to whole crowns, nightly backups kept for 30 days,
and a sample-data command with the 2026/27 school year and its Czech holidays.

## The bench

The same as round 5 of the tea shop, with one change of scale:

- **Sonnet 5.5 at effort medium** for every session and every subagent, auto mode, the
  default output style.
- **One git worktree per tool**, from the same commit, with the README removed — it names the
  architecture and the claim, and no tool may read it. Each tool has its own auto-memory
  folder, because in round 2 a shared one [leaked a decision between tools](/blog/nine-ways-to-build-one-tea-shop/).
- **I ran every tool by hand**, one terminal each, and followed a fixed answer table: `ok` to a
  plan that matches the first message, the line of the first message when it asks about a
  decided thing, `your pick` for anything else.
- **Cost** is each tool's transcripts priced at list prices, subagents included. **Working
  time** counts only gaps of three minutes or less, so the time a tool waited for me does
  not count.
- **Quality** is [Code Judge](/blog/how-code-judge-scores-a-project/), with a 60-item
  checklist I wrote before any tester walked a result.

The tools: plain Claude Code, [spec-kit](https://github.com/github/spec-kit) 1.2.5,
[BMAD](https://github.com/bmad-code-org/BMAD-METHOD) 7.1.0 (headless, so it does not stop at
every step), [Superpowers](https://github.com/obra/superpowers) 7.0.2, and my own
[spex](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/spex) 4.2 —
twice.

## The results

| Run | Code Judge | Works | Code | Tests | Checklist, of 60 | Cost | Working time | Wall time |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| **spex-lean** | **69.8** | 73 | 65.2 | **70** | 58 | 9.57 USD | 76 min | 2 h |
| spex | 66.3 | 71 | 63.6 | 60 | 59 | 23.93 USD | 153 min | 8.7 h |
| Plain Claude Code | 59.0 | 67 | **73.1** | 16.7 | 58 | **8.27 USD** | **45 min** | 1.3 h |
| Superpowers | 59.0 | 67 | 59.1 | 40 | 58 | 11.66 USD | 68 min | 2.3 h |
| BMAD | 54.4\* | 65 | 72.3 | 0\* | 59 | 121.41 USD | 524 min | 19 h |
| spec-kit | 51.9 | 63 | 67.5 | 0 | 54 | 19.61 USD | 102 min | 3.7 h |

\* BMAD's tests failed inside the judge on a DNS fault of my container VM; alone, all 35 pass.
So its Tests angle was never really measured. Each 10 % of planted bugs caught adds 2 points
to the total: at plain's catch rate BMAD would score about 59, at spex-lean's about 70 — in
either case at 15 times the cost.

**Every tool built the thing.** 54 to 59 of 60 checklist items passed everywhere. A parent
signs in from a link in the outbox, the office plans the timetable around the teachers' hours,
lessons get cancelled and made up, invoices go out, the bank CSV matches payments. The first
surprise of the round: on features alone, a 1,700-word idea with ten written decisions is not
hard for any of them.

**The gap is in the tests.** Code Judge plants ten small bugs, one at a time, and runs each
project's own tests. spex-lean's tests caught 7 of 10. Plain's caught 1 of 6 — its suite runs
and passes, and it barely notices when the money rules break. spec-kit's suite does not run at
all on a fresh checkout (a missing module), so it caught nothing.

**Plain writes the cleanest code.** 73.1 on Code, the best of the six. Fast, one session,
readable. It also fails its own build (strict `tsc`) and its lint, which a new developer on
day one would hit.

## Against the rule

My rule: *cheaper and faster at the same quality, or far better at more cost*. Code Judge
reads it as: 5 points or less is the same outcome; 15 or more is far better, at up to 1.25
times the cost; in between, the better result wins only if it is not more costly.

| Run | Against plain | Verdict |
|:--|:--|:--|
| spex-lean | +10.8 points at 1.16× the cost | better, and inside the cost limit |
| spex | +7.3 at 2.9× | better, far too costly |
| Superpowers | 0 at 1.4× | the same, more costly |
| BMAD | −4.6 at 14.7× | the same, fifteen times the cost |
| spec-kit | −7.1 at 2.4× | worse and more costly |

For the first time in six rounds, a planning tool beats plain Claude Code without paying a
multiple for it. Not by the 15 points my rule calls "far better" — by 10.8, at 16 % more money.
I take that as a real, modest win, from one run, and I would want a second run before I bet on
the exact number.

But read the table the other way, too. spec-kit and BMAD plan more than anyone — specs,
plans, task lists, architecture documents, one agent per story — and they are the two lowest
scores, at 2.4 and 15 times the cost. Even with BMAD's tests measured properly, the best it
could do is match spex-lean at thirteen times the price. **Planning is not what pays. A cheap plan, built
without losing the context, is.**

## spex against spex-lean

The two spex rows are the most useful pair in the whole series, because they are the same
plugin, the same first message, the same answers and the same frozen copy of spex 4.2. The only
difference is how I ran the build.

spex 4.2 works in three steps. `/spex:init` sets up a Beads ticket store. `/spex:new` reads the
idea and shows **one screen**: the split into specs, the questions it still has, and every pick
it is about to make, for the owner to correct. Then it writes the specs — 17 and 18 of them
here, from `001-foundation-staff-sign-in` to `018-concerts` — and one epic of tickets for
each. `/spex:build` builds an epic: the tests and the code of all its tickets in one pass, then
the spec's acceptance check, then one commit. With `all`, it goes straight on to the next ready
epic until nothing is left.

- **spex**: I ran `/spex:build` with no argument. That builds one epic and stops. I typed
  `/clear` and `/spex:build` again — 17 times. Each build session started from nothing: it read
  the spec, the list of changes the earlier epics had made, and the code it needed, all over
  again.
- **spex-lean**: I typed `/spex:build all` once. One session built all 18 epics, and Claude
  Code compacted its context by itself when it filled up.

| | spex | spex-lean | Change |
|:--|--:|--:|--:|
| Cost | 23.93 USD | 9.57 USD | −60 % |
| Working time | 153 min | 76 min | −50 % |
| Wall time | 8.7 h | 2 h | −77 % |
| Code Judge | 66.3 | 69.8 | +3.5, the same outcome |
| Planted bugs caught | 6 of 10 | 7 of 10 | |
| Lines of code | about 20,000 | about 13,600 | −32 % |

More than half the money of the split run bought nothing. The reason is the same one that sank
spex 3 in the first post: **with prompt caching, a token you re-read costs about a twentieth of
a token you write.** One long session writes its context once and then re-reads it cheaply,
turn after turn. Seventeen fresh sessions write seventeen contexts from scratch — the harness,
the skill, the specs, the code — and each one first has to work out again what the one before
it knew.

The intuition said the opposite. A fresh session per epic feels clean: no stale context, no
compaction, each epic judged on its own. On this build, the one long session with automatic
compaction was cheaper, faster, smaller and slightly better. The written plan is what made
that safe — the specs, the tickets and a short list of what the build did differently are on
disk, so a compacted session loses its chat, not its place.

:::note
The split was my mistake, not spex's design: the round's brief said `/spex:build all`, and I
typed the shorter command. But it is a mistake any user can make, and the plugin let me. A
build that has more epics ready should go on by default.
:::

## What it does not show

- **One run per tool.** A second run can move a cost by a few dollars and a score by a few
  points. The spex-lean lead of 10.8 is inside what I would call a real difference, not far
  inside it.
- **The first finish line only.** The brief had two owner change requests ready — block
  families who are 30 days late with a payment, then a new kind of course — to see how each
  tool's code takes a change across services. No run got that far in this round. That is
  where I expect planning to matter most, and it is the next measurement.
- **The judge had a bad day.** Four of six scores were resumed after a crash, BMAD's tests
  failed on a DNS fault, and spex-lean's first score was 51.8 until I fixed my own install
  line. All of it is in
  [`RESULTS.md`](https://github.com/lukaskellerstein/claude-my-marketplace/blob/main/docs/spex/data/round-6/RESULTS.md),
  and the [Code Judge post](/blog/how-code-judge-scores-a-project/) has the details.
- **Not quite the same input for everyone.** Superpowers' first message missed its first
  line, and part of its run used Opus. spec-kit never ran its clarify or converge steps. BMAD
  ran 19 hours, past the brief's limit of 8.

## What I take away

1. **On a bigger build, a cheap plan pays — a little.** spex-lean is the best result of the
   round at 1.16 times plain's cost. It is the first time I can say that about any planning
   tool.
2. **The win is in the tests, not the features.** Every tool built almost the whole
   checklist. The planned build wrote tests that catch broken money rules; plain's mostly did
   not.
3. **Heavy planning still does not pay.** spec-kit and BMAD planned the most and scored the
   lowest, at 2.4 and 15 times the cost.
4. **Keep the session.** Splitting one build into seventeen fresh sessions cost 2.5 times as
   much for no gain. Let the context compact; keep the plan on disk so that compaction is
   safe.
5. **Check the ruler before the result.** One missing install line moved a score by 18
   points. Read the runs line of a scorecard before its total.

## The code and the data

- **The test project:** [spex-songthrush](https://github.com/lukaskellerstein/spex-songthrush).
  `IDEA.md` and the README with the claim are on `main`; each tool's result is a branch:
  `whole/plain`, `whole/spex`, `whole/spex-lean`, `whole/speckit`, `whole/bmad`,
  `whole/superpowers`.
- **The measurements:** [`docs/spex/data/round-6/`](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/docs/spex/data/round-6)
  in claude-my-marketplace — the brief, the answer sheet, the Code Judge task file, every
  result file and scorecard, and [`RESULTS.md`](https://github.com/lukaskellerstein/claude-my-marketplace/blob/main/docs/spex/data/round-6/RESULTS.md).
- **The tools I wrote:** [spex](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/spex)
  (the frozen 4.2 copy used here is in `round-6/spex-4.2/`) and
  [Code Judge](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/code-judge).
- **The small project:** [spex-kettlebird](https://github.com/lukaskellerstein/spex-kettlebird),
  and [the first post](/blog/nine-ways-to-build-one-tea-shop/) about it.
