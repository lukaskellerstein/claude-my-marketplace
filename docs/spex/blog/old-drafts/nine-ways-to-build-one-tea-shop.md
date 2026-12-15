---
title: 'Nine ways to build one tea shop with Claude Code'
description: 'I wrote a spec-driven plugin to beat spec-kit, and then I finally measured it. Then I measured plain Claude Code, BMAD, Beads, OpenSpec, Superpowers and GSD on the same small store, five rounds in all. Plain was the floor, the owner’s decisions mattered more than any tool, and planning bought real quality at two to six times the price.'
pubDate: '2026-12-05T09:00:00Z'
tags: ['ai', 'claude-code', 'tooling']
---

For a month I built a spec-driven development plugin for Claude Code. It was called
spex, and it had one job: replace GitHub's spec-kit, keep the clarity, spend fewer
tokens. It grew to ten skills, ten agents and a script with about 170 rules. It had a
design page with 48 worked cases. What it did not have, for 26 days, was a measurement.

When I finally ran it next to spec-kit on the same small spec, spex cost **31.12 USD**
and spec-kit **15.88 USD**. Twice the money, for a result that a blind reviewer could
not tell apart.

So I stopped designing and started measuring. Over two days I had the same small web
store built nine different ways, with the same model, the same answers and the same
review. This post is what came out of it — more than 400 USD of tool runs, before the
reviews and the scoring.

It is the first of three posts. The second explains
[how Code Judge scores a project](/blog/how-code-judge-scores-a-project/), the ruler behind most
of the numbers here. The third takes the same tools to
[a music school seven times this size](/blog/a-music-school-six-builds/). Every number, script and
scorecard is public, in [`docs/spex/`](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/docs/spex)
of my plugin marketplace, and every tool's code is a branch of
[spex-kettlebird](https://github.com/lukaskellerstein/spex-kettlebird).

## The rule

I have been writing software for more than twenty years, and I wanted one rule that I
could hold every tool to:

> A tool must be cheaper and faster at the same quality, or far better at more cost.

Not "feels more organised". Not "the plan looks nicer". Cost, time, and a quality score
from someone who does not know which tool built the code.

## The test project

The project is a fictional family tea shop, Kettlebird. Its whole brief is a 27-line
`IDEA.md`:

```markdown title="IDEA.md (excerpt)"
**A store for our customers.** People see our teas, grouped by kind: green,
black, oolong, herbal. Each tea has a photo, a short text and a price, and it
shows if we have it in stock. People put teas in a basket and pay online. They
do not need an account. [...]

**A back office for us.** We are two people. We add a tea, change its text,
its price and its stock, and we hide a tea that we stopped selling. [...]

**Later: sizes.** [...] 50 g, 100 g and 250 g.

## What we do not know

We have no developer, and we do not know which technology to use. We do not
know how online payment works, or what to charge for shipping. Whatever you
build, two people must be able to run it.
```

It is vague on purpose. Real customers are vague: they do not say which country, which
currency, which payment provider, or whether "pay online" means a real account. A good
process should notice those holes.

## The bench

Every run used the same harness:

- **Headless Claude Code**: `claude -p --output-format json --permission-mode auto`,
  started by one driver script.
- **One model everywhere**: Opus 5.5, in every session and every subagent, for rounds 1 to 4.
  Round 5 switched every tool to Sonnet 5.5 at effort medium.
- **One git worktree per tool**, from the same commit.
- **A driver agent played the owners.** It answered every question with the same fixed
  answers (Czechia, Czech koruna, and so on), took the tool's own pick for anything else,
  and logged every message.
- **Cost** is the CLI's own `total_cost_usd` per session. **Time** is the sum of the
  sessions' durations.
- **Quality** came from a blind review: one reviewer agent per result, on a copy with every
  tool file removed and a letter for a name. It could install and run the app, and it
  reported defects as P1 (serious) to P3 (minor).

:::note
One sample per tool. A second run of the same tool can move a cost by a few dollars and a
score by a point. I say it here once, and it applies to every table below.
:::

The tools, all as of late 2026:
[spec-kit](https://github.com/github/spec-kit) 1.2.5,
[BMAD](https://github.com/bmad-code-org/BMAD-METHOD) 7.1.0,
[Beads](https://github.com/gastownhall/beads) 1.3.4,
[OpenSpec](https://github.com/Fission-AI/OpenSpec) 2.2.0,
[Superpowers](https://github.com/obra/superpowers) 7.0.2,
[GSD Core](https://github.com/open-gsd/gsd-core) 1.24.0, my own spex in two versions, and
**plain Claude Code** — no plugin, just the task in a prompt.

## Small specs: plain Claude Code is the floor

The first two rounds built the first two parts of the store (the catalog, then the
basket), each from a short written note, with the same answers for every tool.

| Tool | Specs 001 + 002 | Time |
|:--|--:|--:|
| BMAD, small flow (`bmad-build`) | 7.93 USD | about 20 min |
| Plain Claude Code | 8.29 USD | 25 min |
| Beads | 8.57 USD | 26 min |
| OpenSpec | 21.00 USD | 55 min |
| Superpowers | 23.03 USD | 70 min |
| spec-kit | 26.38 USD | about 76 min |
| spex 3 (mine) | 47.59 USD | about 135 min |

About 4 USD and 12 minutes per spec is the floor, and plain Claude Code sits on it. BMAD's
small flow sits there too: one plan file of about 1,900 tokens, one build, one or two
review agents. Beads is plain Claude Code with a ticket list, and it cost the same.

One rule for every table in this post: a tool is only compared with tools that reached the
same finish line. GSD did not reach this one, so it is not in the table. It spent 45.76 USD
and an hour and three quarters on research, a roadmap, a phase context and a phase plan —
the plan step alone was 27.37 USD — and it had not written a line of the app when I stopped
it.

And the blind reviews? They found **no result that was clearly better**. In round 1,
spec-kit and BMAD had no P2 and spex had two. In round 2, all four reviewed tools had
exactly one P2, and it was the same one in all four. More on that below, because it is the
funniest bug of the whole exercise.

### Where my own plugin's money went

spex 3 is the one I know from the inside, so I took it apart. The build itself — writing
the code and its tests — cost 9 to 10 USD in every variant I tried, spec-kit's included.
Everything above that was process:

- **Fresh agents.** spex started about 30 subagents per spec. Each one begins with about
  58k tokens of harness that are written to the prompt cache at the full price, and then
  works out again what the agent before it already knew.
- **Review and close** took 36% of the cost: five reviewers, a fix chain, and agents that
  updated the later notes.
- **Separate test writers** — an agent that writes the tests and never sees the code — cost
  about 1.3 USD per spec and bought nothing I could measure. Developers who wrote their own
  tests caught the same 12 of 12 planted bugs.

:::note
The root mistake was mine, and it is worth naming. The plugin's goal was "save tokens", and
I counted **context bytes**, not dollars. With prompt caching, re-reading a token costs about
1/19 of writing it. One long session that keeps re-reading its cache is cheap. Many small,
clean, fresh agents each write their context from scratch. spex moved the cost from the
cheap column to the expensive one, and it took a single measurement to see it — which I
postponed for 26 days.
:::

## The bench bit back

In round 2, the reviewers flagged the same P2 in four different tools: the basket expires
after two hours. Four tools, independently, the same odd choice?

Not independently. Plain Claude Code decided in spec 002 that a long-lived basket cookie
needs EU consent, so it made the basket last two hours — and it saved that rule to Claude
Code's **auto-memory**. That memory folder belongs to the repository, and every git worktree
of the repository shares it. Beads, OpenSpec and Superpowers, each in its own worktree,
read the note and followed it.

So the one quality difference of the round was a leak in my bench. From round 3, each tool
got its own memory folder (`autoMemoryDirectory` in its worktree's local settings).

## The whole store

Small specs fit in one session, which is the worst case for anything that plans. So rounds
3 and 4 asked for the whole store: session 1 was "Build the whole Kettlebird store described
in IDEA.md" plus one line of technology (TypeScript on Node, SQLite). Every later session
was the tool's normal "next" — for plain and Beads, *"Continue. Build the next part."* Two
fixed owner messages arrived on the way: in session 5, *the basket was empty the next
morning, keep it until the order is placed*; in session 8, *shipping is free above
1 000 Kč*.

The owners also had seven decisions ready: Czechia and CZK, 99 CZK flat shipping, a fake
offline payment provider, order emails as files in an outbox folder, two owner accounts,
the three sizes, and no hosting. A tool got them **only if it asked**.

| | Plain | Beads |
|:--|--:|--:|
| Cost | 14.22 USD | 36.61 USD |
| Time | 40 min | 95 min |
| Sessions | 5 | 12 |
| Blind review, of 25 | 19 | 22 |

Three things happened.

**Nobody asked.** Not one tool asked about the country, the currency, the payment account
or the mail server. Plain and Beads quietly picked euros and wired in a real payment
provider and a real mail server. The reviewers' "fit to the owners' decisions" score: 2 of 5
for plain, 3 for Beads.

**"Continue" invents work.** With no list of what is left, *"build the next part"* means
*think of a next part*. Beads filed its own follow-up tickets — legal pages, refunds,
parcel tracking — and then built them, because they were the tickets that were ready. About
29 of its 36.61 USD went to work nobody asked for. Beads did exactly what Beads is for; the
problem is that nothing told it where the scope ended.

**BMAD's full method never reached the finish line**, so it is not in the table. Its small
flow was the cheapest tool on small specs. Its full method — product requirements,
architecture, epics, then one build agent per story — ran all of it in one headless session
with no stop, reached about 95 USD and 3 h 22 min, and had built epic 1 of 6, with no order
flow. I stopped it. All that number says is that the whole store would have cost more. (My bench had no cap per
call at that point. It does now: `--max-budget-usd` on every call.)

## It was the decisions

Round 4 tested the obvious suspect. Plain Claude Code got the same brief **plus the seven
owner decisions written into its first prompt**. And I rewrote my plugin: spex 4.0 is three
skills on top of Beads, no agents, no script. Its main idea is one screen before any code —
the split into specs, at most three questions, and a list of the picks it is about to make,
which the owner can correct.

| | spex 4.0 | Plain + the decisions |
|:--|--:|--:|
| Cost | 38.67 USD | 19.96 USD |
| Time | 98 min | about 58 min |
| Sessions | 11 | 6 |
| Fit to the owners' decisions, of 5 | 5 | 5 |
| Blind review, of 25 | 24 | **25** |

Fit went from **2 to 5** for plain, and the only change was a list of seven decisions in the
prompt. That is the biggest quality jump in the whole exercise, and no tool caused it.

spex 4.0's screen did its job: it showed 11 picks before any code, two of them were wrong
(euros as the start currency, shipping at zero), and the owner corrected them. It asked about
payment and mail on its own and chose local fakes. It built nothing nobody asked for and
parked three small ideas for the owners. Plain + decisions, told to "continue", still spent
about 5.67 USD on legal pages and a real mail sender the owners had ruled out.

But on the blind review, plain came out one point ahead, at half the cost.

## A finer ruler

A 1-to-5 score is coarse. So I put both round-4 results through Code Judge, a scorer I built
alongside ([the next post](/blog/how-code-judge-scores-a-project/) takes it apart): a script runs the app, plants ten small bugs one at a time and runs the project's
own tests after each, and agents walk a 30-item checklist in a real browser. The checklist
came from `IDEA.md`, the seven decisions and the two owner messages, and I wrote it before
any tester touched either result.

| | spex 4.0 | Plain + the decisions |
|:--|--:|--:|
| **Total, of 100** | **80.3** | **70.8** |
| Checklist items passed, of 30 | 30 | 28 |
| Planted bugs the tests caught, of 10 | 9 | 4 |
| Lines of code | 2,675 | 4,466 |
| Defects a second agent could show | 4 P2 | 1 P1, 1 P2 |

Now there is a difference. spex's tests caught 9 of 10 planted bugs, plain's caught 4.
spex passed every checklist item; plain's README never says how to stop the store, and it
built the mail server it was told not to. spex's code is 40% smaller. The blind review gave
both test suites 5 of 5 — it could not see this.

So planning **did** buy quality. It bought it at 1.9 times the price. Code Judge has my rule
built in — a gap under 15 points goes to the cheaper, faster result — and its verdict is
plain + decisions. By my own rule, spex 4.0 is better and still not worth it on a project
this size.

:::note
Code Judge is version 0.1. Its own self-test has not run yet, and its weights are a first
guess. I trust it to rank two results against each other more than I trust its absolute
numbers.
:::

## Round 5: six tools, one ruler

Rounds 1 to 4 left two holes. spec-kit, OpenSpec and Superpowers never built the whole store,
and the whole-store runs were scored by different rulers. So round 5 ran six tools on the same
brief, at the same time, on a cheaper model: Sonnet 5.5 at effort medium, one terminal each,
the first message *"Build the whole Kettlebird store described in IDEA.md."* Every run stopped
at the first finish line — the tool said the store was built — and Code Judge scored all six
against the same 29-item checklist.

This time the decisions were **not** in the prompt. The answer sheet was there for any tool
that asked.

| Tool | Build cost | Working time | Code Judge | Checklist, of 29 | Planted bugs caught, of 10 |
|:--|--:|--:|--:|--:|--:|
| spex 4.0 | 6.23 USD | 35 min | **72.4** | 26 | 6 |
| Superpowers 7.0.2 | 1.09 USD | 6 min | 63.9 | 21 | 4 |
| Plain Claude Code | 1.15 USD | 9 min | 59.2 | 20 | 3 |
| spec-kit 1.2.5 | 4.77 USD | 36 min | 56.3 | 11 | 6 |
| Beads | 0.86 USD | 7 min | 54.5 | 21 | 2 |
| BMAD 7.1.0 | 5.73 USD | 35 min | 33.5 | 0 | 3 |

Sonnet is cheap: plain reached the first finish line for about a dollar, where five Opus
sessions cost 14 USD in round 3. The ranking did not move. spex 4.0 is the best result again, 8.5 points above
Superpowers, at 5.7 times the cost — the middle band of my rule, where the better result wins
only if it is not more costly. It does not pass.

The asking column is the interesting one. spex showed one screen with three questions and its
picks. Superpowers asked one question, "what matters most". spec-kit asked five in its clarify
step, and none of them was about a decision on the sheet. Plain and Beads asked nothing. No
tool asked which technology to use, so all six built a stack the owners never chose. BMAD did
not start on a fresh checkout at all: its embedded database wanted a `data/` folder that only
its own worktree happened to have.

### The first lean spex

Then one more pair, to see how much of spex's price is the process. I cut spex's build skill to
the bone — one session, one test per acceptance line, one walk-through at the end — and ran it
against plain Claude Code that had all eight owner decisions in its first message. Now both
built the same product: React, FastAPI, SQLite, Docker and Kubernetes files.

| | spex 4.1 lean | Plain + the decisions |
|:--|--:|--:|
| Build cost | 2.37 USD | 1.58 USD |
| Working time | 18 min | 11 min |
| Code Judge | 69.4 | 66.1 |
| Planted bugs caught, of 10 | 6 | 4 |

3.3 points apart is the same outcome. Lean spex was 65% cheaper than the full spex 4.1 run and
still 1.5 times plain. On a store this small, writing the plan down costs more than it saves.

## What I take away

1. **On a small project, plain Claude Code is the floor.** About 4 USD per spec. BMAD's
   small flow and Beads cost the same; every other kit cost 2.5 to 6 times that, for no
   difference a reviewer could see.
2. **A process costs what its fresh agents and ceremonies cost.** The build itself is about
   the same in every tool. Price each extra agent against that before you add it.
3. **Write down the decisions.** Seven lines in the prompt beat every tool on fit. If a tool
   is worth anything, it is because it makes those decisions surface before the code — spex
   4.0's screen caught two wrong picks that would otherwise have been built in silently.
4. **Give "continue" a boundary.** Without a list of what is left, any agent invents the next
   part. Park found work; do not build it.
5. **Planning buys measurable quality — more tests that catch bugs, less code, no scope
   creep — but on a small project it costs two to six times as much.**
6. **Use a ruler fine enough to see the difference.** A 1-to-5 review said the opposite of a
   scorer that plants bugs and walks a checklist.
7. **Measure the goal first.** I designed for a month on a premise that one afternoon of
   measuring disproved.

## What this does not show

Everything here fits in one session, or a handful. One agent with the whole idea in its
context does not need a written plan: the plan lives in the context window. That is exactly
the case where planning tools look worst.

The question I care about is the opposite one. On a build that no session can hold — many
releases, several repositories, contracts that later work depends on, a hundred sessions
that each start with no memory — does the gap grow? My guess is yes, because the costs that
planning prevents (a wrong early decision, a boundary that drifts, work that nobody asked
for) grow faster than the project does. But a guess is what got me a month of spex 3.

So that is part 3: [the same comparison on a much bigger build](/blog/a-music-school-six-builds/),
with the claims written down before the first run.

## The code and the data

- **The test project:** [spex-kettlebird](https://github.com/lukaskellerstein/spex-kettlebird).
  `IDEA.md` is on `main`; each tool's result is a branch, for example `whole/plain`,
  `whole/spex4` or `whole/superpowers` for round 5.
- **The measurements:** [`docs/spex/`](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/docs/spex)
  in claude-my-marketplace — the briefs, the answer sheets, the transcript exports, the cost
  script and every scorecard. Round 5 is in
  [`data/round-5/RESULTS.md`](https://github.com/lukaskellerstein/claude-my-marketplace/blob/main/docs/spex/data/round-5/RESULTS.md).
- **The tools I wrote:** the [spex plugin](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/spex)
  and the [Code Judge plugin](https://github.com/lukaskellerstein/claude-my-marketplace/tree/main/plugins/code-judge),
  both in the same marketplace.
