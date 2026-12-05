# spex

Spec-driven development on top of [Beads](https://github.com/gastownhall/beads) (`bd`).
You say what you want in plain words. spex splits it into short spec files in git, and
makes one Beads epic for each spec, with its tasks, priorities and order. Then one session
builds an epic in one pass, with one commit. Beads keeps the work, git keeps the specs, and
[b9s](https://github.com/vanderheijden86/b9s) shows the board.

> **Status:** spex 4.1.0 · 2026-12-02. 4.1 asks about the stack on its first screen,
> builds an epic in one pass with one commit, and puts the data of a later spec into the
> earlier one ([Cost goal](#cost-goal)). 4.0.0 (2026-12-01) was a rewrite: 3.x had 10
> skills, 10 agents and a script, and it cost about twice as much as spec-kit for a result
> that was not better ([Why 4.0](#why-40)). 4.0 has 3 skills and nothing else.
> The goal: each spec costs at most plain Claude Code + 15%, in money and in time. The
> first measured run missed it: a better result, at about twice the cost ([Cost goal](#cost-goal)).
>
> **The design:** [`README.html`](README.html) shows the flow as one diagram, with a path
> for each case. GitHub does not render HTML, so open the page in a browser.

## The three commands

| Command | What it does | What it leaves |
|:--|:--|:--|
| `/spex:init` | once per repo: checks for `bd` and `b9s`, runs `bd init`, adds the spex rules to `CLAUDE.md` | `.beads/`, `AGENTS.md`, the Beads and spex blocks in `CLAUDE.md`, `specs/` |
| `/spex:new <words>` | takes an idea, a change or a bug; shows the split on one screen; after your `ok` writes the specs and the tickets, commits and pushes | `specs/NNN-name.md`, one epic per spec with its tasks; for a bug, one bug ticket |
| `/spex:build [epic\|all]` | builds one epic in this session (with `all`: every ready epic), in one pass: the tests and the code of all its tickets, a check of the spec's Acceptance, then the close and one commit | the code, one commit per epic, closed tickets, bug tickets, work filed for later |

```mermaid
flowchart LR
  classDef you fill:#fef3c7,stroke:#b45309,color:#111
  classDef cmd fill:#dbeafe,stroke:#1d4ed8,color:#111
  classDef store fill:#f3f4f6,stroke:#374151,color:#111

  words(["your words"]):::you --> new["/spex:new"]:::cmd
  new --> screen{{"one screen: the split, the stack, questions with picks"}}:::you
  screen -- ok --> specs[("specs/NNN-name.md<br/>in git")]:::store
  screen -- ok --> tickets[("Beads: one epic per spec,<br/>tasks, order, spec_id")]:::store
  tickets --> build["/spex:build"]:::cmd
  specs --> build
  build --> code[("code and tests,<br/>one commit per epic")]:::store
  build -- "found work" --> tickets
  tickets -. "bd dolt push / pull" .-> remote[("refs/dolt/data<br/>on origin")]:::store
  tickets -. "b9s" .-> board(["the board"]):::you
```

Every skill is user-invoked only (`disable-model-invocation: true`). Run `/clear` between
two commands: the state is in the files and in Beads, never in the chat. Typing
`/spex:build` after `/spex:new` is the approval of the plan.

## Install

```text
brew install beads                                  # bd 1.3 or later (or: npm install -g @beads/bd)
brew install vanderheijden86/tap/b9s                # optional: the board
/plugin install spex --marketplace lukaskellerstein/claude-my-marketplace
```

Then, in a git repo:

```text
/spex:init
/spex:new A tea shop for a family business: a catalog, a basket, checkout with card payment, …
ok
/clear
/spex:build
```

## Your words: an idea, a change or a bug

`/spex:new` takes any words, as text or as a file path, and decides the kind:

| You write | Kind | spex does |
|:--|:--|:--|
| "A tea shop: catalog, basket, checkout …" | idea | new specs, one epic for each, with tasks and order |
| "From now on, shipping is free above 1 000 Kč." | change | edits the spec (What, Acceptance, a line under Changes), adds tickets, closes the ones that no longer apply |
| "A customer's basket was empty the next morning." | bug | one bug ticket with the steps, linked to its spec |

The screen before any write shows the split, the stack, and at most 8 questions. Each
question has 2 to 4 choices (A, B, C) and spex's pick. Every other open point gets spex's
own pick, in a list under "My picks". You answer in one line:

```text
ok                      every pick
ok, 2B                  every pick, but choice B for question 2
ok, 2B, 4: EUR, Germany every pick, choice B for 2, and your own answer to 4
```

Each answer and each pick is written under Decisions in the spec, with where it came from,
for example `(answer 2B)`.

- **The stack:** when the repo has no code yet, or your words add a new part (a frontend to
  an API), the backend language and framework, the frontend and its framework, and the data
  store are questions. spex picks the smallest stack that fits: few packages, one process,
  pages made on the server unless the words need a rich UI. A stack named in your words,
  the repo or `CLAUDE.md` is never asked again.
- **Never a silent choice:** money (currency, prices, tax, shipping), outside services and
  accounts (payment, mail, hosting), law, and who signs in. Each one is a question or a
  listed pick that you see before `ok`.
- **No real accounts by default:** a pick for an outside service is a local fake behind one
  interface. A pick never adds hosting that you did not ask for.
- **Nothing dropped:** every part of your words lands in a spec, or in a spec's "Not this".
  The screen lists what is left out.

These rules come from a measured run. Plain Claude Code and Beads built the whole tea
shop without one question. Both picked a real payment provider and no mail outbox,
against the owners' decisions. Plain also picked the wrong currency.

## The spec file

One file for each spec, about one screen long. It says what must be true and why. Status
does not go here: it lives in Beads.

```markdown
# 003 Checkout

Epic: kb-7f2

## Why
The owners want to sell online, so a buyer must be able to pay for the basket.

## What
- A buyer pays for the basket with a card, and gets an order email.

## Not this
- Shipping options other than one flat price (none planned).

## Acceptance
- A1 A paid order has the basket's lines, the shipping price and a total.
- A2 A failed payment leaves the basket as it was.

## Your words
> IDEA.md lines 14 to 22

## Decisions
- D1 2026-12-01 The payment provider sits behind one interface, so a real one can replace the fake.

## Changes
- 2026-12-03 Free shipping above 1 000 Kč · "From now on, shipping is free for orders above 1 000 Kč." · kb-7f2.6
```

## The tickets

`/spex:new` makes the whole tree in one `bd create --graph` call:

- one **epic** for each spec, with the spec file's path and its Why as the description, and
  the spec's Acceptance lines,
- its **tasks** under it, each with acceptance criteria, a priority (P1 the main path, P2
  the rest, P3 polish), and the Acceptance lines of the spec that it makes true
  (`Covers: A3, A5`). Every Acceptance line has at least one task,
- **order** only where one task needs another, and between epics where one spec builds on
  another,
- `spec_id` on every ticket, set to the spec file's path.

The board shows the text fields as Markdown, so every acceptance check is one list line.
The board does not show `spec_id`: the epic's description names the spec file.

Useful `bd` commands:

```text
bd ready                       # what can start now
bd list --spec specs/003       # every ticket of spec 003
bd epic status                 # how far each epic is
bd graph --all --html > g.html # the dependency graph in a browser
```

`/spex:build` fixes the ready bugs first, in one pass with one commit. Then it closes any
epic whose tasks are all done (`bd epic close-eligible`), and builds one epic in one pass.
It reads all the open tickets of the epic in one call and claims them. It writes the tests
for every acceptance item and the code for all the tickets together, and runs every test
until all pass. Tests and runs never use real keys of outside services. Then it names a
test for each Acceptance line, runs the app once if it is an app, and updates the README
where the people who run the app do something new. It closes the tickets, each with its
reason, and the epic, with one commit. `/spex:build all` goes on to the next ready epic in
the same session.

Work it finds that is in no ticket becomes a new ticket (`discovered-from`), so no ticket
grows:

| The found work | It becomes |
|:--|:--|
| the spec's Acceptance needs it | a task under the epic, built in the same pass |
| something works wrong against a spec | a bug, fixed first by the next build |
| anything else | a task with the label `later`, deferred: it waits for your `/spex:new` |

The last row matters for cost. Beads alone filed its own follow-up tickets (legal pages,
refunds, tracking) and built them in 11 more sessions. That was about 29 of its
36.61 USD for the whole store. See them with `bd list --status deferred -l later`.

## Two developers

The tickets are not in a git branch. Beads keeps them in a Dolt database and sends them to
the same `origin`, on the ref `refs/dolt/data`:

1. `/spex:new` commits the spec files, then runs `git push` and `bd dolt push` at the same
   moment. A colleague runs `git pull` and `bd dolt pull` and sees both.
2. `/spex:build` pushes the commits and the tickets after your `ok`.
3. A new clone runs `bd bootstrap` once.

Two new tickets never clash: their ids are hashes, and Dolt merges field by field. Two
people who claim the same ticket before they sync get a conflict on the pull. A pull
request does not show ticket changes: GitHub shows branches, not `refs/dolt/data`.

## The board

[b9s](https://github.com/vanderheijden86/b9s) shows the tickets as a tree and as a board
with one lane per epic, in the terminal (`b9s`, then `b` for the board) or in a browser
(`b9s web`, at `127.0.0.1:7979`). It reads through `bd` and writes only through `bd`. It
costs no model tokens. A changed status on the board changes what the next build takes.

## What spex does not do

- No worktree per spec, and no separate plan, implement and review phases.
- No subagents. One session does the split, and one session builds an epic, or every
  ready epic with `/spex:build all`. Which of the two costs less is not measured yet.
- No work that you did not ask for. Found work outside a spec waits for you.
- No script and no gates. Beads keeps the order, and the tests say when a ticket is done.
- No pushes without your `ok`.

## Why 4.0

spex 3.x had 10 skills, 10 agents and a script with about 170 rules. Measured on the
test repo `spex-ecommerce` (a tea shop), with the same notes, answers and model for every
tool:

| Run | Tool | Cost | Time |
|:--|:--|:--|:--|
| spec 001 | spex 3.1.0 | 31.12 USD | 96 min |
| spec 001 | spec-kit 1.2.5 | 15.88 USD | 51 min |
| specs 001 + 002 | spex 3.2.0 | 47.59 USD | |
| specs 001 + 002 | spec-kit | 26.38 USD | |
| specs 001 + 002 | BMAD 7.1.0 | 7.93 USD | |
| specs 001 + 002 | plain Claude Code | 8.29 USD | 25 min |
| specs 001 + 002 | Beads 1.3.4 | 8.57 USD | 26 min |
| whole store | plain Claude Code | 14.22 USD | 40 min |
| whole store | Beads 1.3.4 | 36.61 USD | 95 min |
| whole store | BMAD 7.1.0, full method | about 95 USD, 1 of 6 epics | 3 h 22 min, stopped |

Blind reviews found no result clearly better than another. The money went to the process:

- **Fresh agents.** 30 subagents per spec, each one starts with about 58k tokens that are
  written to the cache at the full price, and each one finds out again what the agent
  before it knew.
- **Review and close** took 36% of the cost: 5 reviewers, a fix chain, and agents that
  corrected the later notes.
- **Three YAML plan files** cost about 6 USD per spec, and the separate test writers about 4
  USD. A build in which the developers wrote their own tests caught the same 12 of 12
  planted breaks.

So 4.0 keeps what plain Claude Code does well (one session, cached context) and adds only
what it lacks: your words split into specs that stay in git, and tickets that remember the
work across sessions and people.

## Cost goal

Each spec costs at most plain Claude Code + 15%, in money and in time, on the same test
repo, with the same or a better blind review. If spex cannot reach that, use Beads alone.

The first measured run (2026-12-02): the whole tea store, with the same owner decisions
and the same two owner changes for both tools. Plain Claude Code got the owner decisions in
its first prompt; spex got them only through its own screen of questions and picks.

| | spex 4.0 | Plain Claude Code |
|:--|:--|:--|
| Cost | 38.67 USD | 19.96 USD (its cap) |
| Time | 98 min, 11 sessions | about 58 min, 6 sessions |
| Blind review, of 25 | 24 | 25 |
| Code Judge, of 100 | 80.3 | 70.8 |
| Checks of the task passed, of 30 | 30 | 28 |
| Planted breaks the tests caught, of 10 | 9 | 4 |
| Lines of code | 2675 | 4466 |
| Work nobody asked for | none, 3 tickets wait as `later` | about 5.67 USD of it |

The result was better, but the cost was about twice plain, so 4.0 misses the goal. The
split screen cost 2.24 USD and caught two wrong picks before any code. The 8 build sessions,
one per epic, cost 33.08 USD: each one read the code again. One sample per tool.

The second run (round 5, 2026-12-02) gave six tools the same idea, all on Sonnet 5.5 at
effort `medium`, up to the first finish line. spex 4.0 got the best Code Judge score, 72.4,
for 6.23 USD and 35 minutes. Plain Claude Code got 59.2, for 1.15 USD and 9 minutes. spex
made 246 model calls and plain made 23. Plain wrote the store in one pass: 17 file writes
and 6 test runs. spex built 28 tickets one after the other: 141 edits, 55 test runs, and a
claim, a close and a commit for each ticket. Its last epic, the tea sizes, took 26% of the
cost, because it reshaped code and tests that earlier epics wrote.

So in spex 4.1, `/spex:build` builds an epic in one pass with one commit, and `/spex:new`
puts data that a later spec adds to into the earlier spec. The checklist lead comes from
the screen of questions, and the test lead from one test for each Acceptance line. Both
stay. The change is not measured yet.
