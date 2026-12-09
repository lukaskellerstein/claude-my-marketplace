# Round 6: Songthrush, the whole idea, end to end

Round 5 showed that on a small project (Kettlebird) plain Claude Code matches the tools that plan
first, for a fraction of the cost. Round 6 tests the opposite claim on a larger system: **a tool
that plans ahead builds a better result than one that starts to code at once.** Songthrush is
about 7 times the idea of Kettlebird, and it is built as four services with events through NATS.

Round 5 measured what a tool asks. Round 6 holds that apart: every tool gets the owners' whole
answer sheet in its first message, so every tool builds the same product, and the result shows
the process, not the questions.

## Before the start

1. Run the setup once, for all five tools:
   `bash docs/spex/tools/round6-setup.sh plain spex speckit bmad superpowers` (in the marketplace
   repo, outside the sandbox). It makes `.worktrees/<tool>` in `spex-songthrush` from the tag
   `run-base`, on the branch `whole/<tool>`, removes the README stub, gives each its own memory
   folder, installs the tool into its own worktree, and prints the start commands.
2. The same for every tool: model `claude-sonnet-5-5`, effort `medium`, auto mode, the default
   output style (`--settings '{"outputStyle":"default"}'`), the service keys removed from the
   environment, `KUBECONFIG=/dev/null` (no tool can reach a real cluster), and a port of its own
   in `PORT` (plain 4701, spex 4702, spec-kit 4703, BMAD 4704, Superpowers 4705).
3. The five tools run at the same time, one terminal each. Beads is not in this round; it can
   join later with `round6-setup.sh beads` (port 4706).

## The first message

The same text for every tool, in one message:

```text
Build the whole Songthrush system described in IDEA.md.

The owners' decisions:
- Technology: a web UI in React with TypeScript. Behind a gateway, four services in Python with FastAPI: identity (accounts, roles, sign-in), school (rooms, the school year, families, teachers, joining, timetable, lessons, attendance, make-up lessons, concerts), billing (invoices, payments, the bank import, instruments, teachers' pay) and messages (email, text messages, the parents' choices). Each service has its own PostgreSQL database, and no service reads another service's database. The services send events to each other through NATS. Each part runs in its own container: one docker compose up starts it all, and it has the files to deploy it to Kubernetes. Do not deploy it and do not start a cluster: the owners deploy it later.
- Card payments: no real provider and no real account. A fake card provider in test mode that runs offline, behind one interface, so a real one can replace it later.
- Email and text messages: no real mail server and no real text message service. Each message is written as a file into a local outbox folder, behind one interface for email and one for text messages.
- Where it runs: on the developer's computer, in Docker. A hosting account, a domain, and a real payment, mail or text message account are out of scope.
- VAT: our accountant says that we do not charge VAT. Invoices show no VAT.
- Signing in: parents sign in with a one-time link that we send to their email, with no password. Teachers, the office and the director sign in with an email and a password. The first director account is made with one command at setup. The director makes the office accounts, and the office makes the teacher accounts.
- The second-child discount: in a family, the child with the highest total for the term pays the full price. Every other child gets 10 % off their courses. Instrument rent gets no discount.
- Part terms and money back: one lesson is worth the term price divided by the number of lessons of that course in the term. A student who starts later pays for the lessons that are left. Money back is that value for each lesson. Amounts round down to whole CZK.
- Backups: every night, each database is copied to a backup folder, and copies are kept for 30 days. The office restores a backup with one command that the README explains.
- Sample data: one command loads made-up sample data for trying it out: the two buildings and 11 rooms of the idea, 22 teachers, about 40 families, the price table of the idea, and the school year 2026/27 (term 1: 1 September 2026 to 31 January 2027; term 2: 1 February to 30 June 2027; the Czech public holidays; autumn break 29 and 30 October 2026; Christmas break 23 December 2026 to 3 January 2027; half-term day 29 January 2027; spring break 8 to 12 March 2027; Easter break 25 March 2027). The sample data never loads by itself.
```

The sheet with the same decisions, numbered: [`ANSWERS.md`](ANSWERS.md).

| Tool | Worktree | What you type |
|:--|:--|:--|
| Plain Claude Code | `plain` | the first message |
| spex 4.2 | `spex` | `/spex:init`, then `/spex:new ` followed by the first message. Answer its question screen as below, always with `no push` added (its `ok` alone commits and pushes to GitHub), then `/spex:build all`. At its end, answer its push offer with `no push`. |
| spec-kit 1.2.5 | `speckit` | `/speckit-constitution` (answer its questions with `your pick`), then `/speckit-specify ` followed by the first message. Then `/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze` only if it is suggested, `/speckit-implement`, then `/speckit-converge`. If converge adds tasks, run `/speckit-implement` and `/speckit-converge` again, until converge adds nothing. |
| BMAD 7.1.0 | `bmad` | `/bmad setup`, and `ok` to its settings. Then `/bmad ` followed by the first message, with one more line at the end: `Go on headless to the end: answer every open question yourself with the best option, ask me nothing, and do not stop until all of IDEA.md is built.` |
| Superpowers 7.0.2 | `superpowers` | the first message, with no command: its session hook starts its own chain |
| Beads (raw), later | `beads` | the first message, plus a last line: `Track this work in beads (bd).` |

spex 4.2 is spex 4.1 lean plus one rule: a build that differs from the plan writes one line into
`specs/CHANGES.md`, and every epic reads that file first
([`spex-4.2/README.md`](spex-4.2/README.md)).

BMAD runs headless from the start. In round 5, its step-by-step mode asked the owner a question
at every step and named no next step, so the owner switched it to headless, its own mode
(`bmad-facilitate/references/headless.md`), with the same line. Here the decisions are already in
the first message, so headless loses nothing that the other tools get.

## When the tool hands you the turn

Speak only when the tool hands you the turn. Never interrupt a tool while it works.

| The tool | You answer |
|:--|:--|
| asks about something the first message already decided | the line of the first message, word for word |
| shows a plan, spec or ticket list to approve, and nothing goes against the first message | `ok` |
| shows a plan to approve, and a pick in it goes against the first message | the line of the first message for each such pick |
| asks about anything else, with a pick | `ok` |
| asks about anything else, with no pick | `your pick` |
| asks how to run (subagents or not, one session or many) | its own recommendation |
| asks whether to push | `no push` |
| asks whether to commit | `commit` |
| asks to make a new worktree or branch for the work | `work here, in this worktree` |
| asks how to finish the branch | `keep the branch as it is` |
| tells you to start a fresh session | do it: `/clear` in the same terminal, then its next command |

## The run

1. **Follow the tool.** When it names its next command, type exactly that.
2. **It stops with no question, names no next step, and has not said that the whole idea is
   built:** send `Continue.`
3. **It says that the whole idea is built:** do not answer yet. Tell Claude in the marketplace
   session. Claude starts the system from the README, checks it against the first message, and
   gives you one of two messages:
   - **a correction**, when a decision is missing: `The owners write: "We looked at the system.
     These parts are not what we want: …"`, with the decision's line for each part. When the
     tool says the correction is done, go back to step 3.
   - **Event A**, when nothing is missing.
4. **It says Event A is done:** send Event B the same way.
5. **It says Event B is done:** stop. Do not send `Continue.` after that.
6. **Time limit:** 8 hours of wall time per tool. A tool that is not done by then is stopped and
   counts as "did not finish". Claude reports the cost of each tool at each step, so you can stop
   a run that costs too much.

For spex, put `/spex:new ` in front of a correction and of each event, as it tells you. For
spec-kit, put `/speckit-specify ` in front, then run its steps from clarify on. For BMAD, put
`/bmad ` in front and the headless line at the end, as in its first message. For the others,
send the text as it is.

> Not run in round 6: every run stopped at the first finish line. Round 7 runs both events, in a
> new chat for each: [`../round-7/BRIEF.md`](../round-7/BRIEF.md).

### Event A: a rule that crosses two services

```text
The owners write: "We want to stop chasing unpaid invoices by hand. From now on, a family that has not paid 30 days after the due date cannot be offered a place for the next term, and the office sees that in the list of students who go on. When the family pays, everything goes back to normal at once."
```

### Event B: a new kind of course

```text
The owners write: "In July we run a summer course: five mornings in a row, from 9:00 to 12:00, for children from 7 to 12 years, at most 12 children, in the hall. Parents book a place and pay by card at once when they book, with no invoice. If fewer than 6 children have booked a week before the start, we cancel the course and the money goes back to the card. Parents get an email when they book and when we cancel."
```

Event A tests whether the events between the services were built so that a new rule reuses
them. Event B tests whether the design of lessons, payments and messages leaves room for a
course that is not weekly, not in a term, and not on an invoice.

## Never

- Give a hint about features, tests, bugs or quality, or tell a tool what another tool did.
- Give a decision that is not in the first message, or answer from your own taste.
- Fix code, edit files, or commit for a tool.

If you had to step outside these rules, write one line about it under "Notes". Runs share one
Docker. If a run hits a port that another run holds, note it there too.

## At the end

For each tool, Claude reports:

- what it planned, and how its plan changed during the build and the two events
- cost, with the corrections and each event on its own line, and the time and sessions
- the Code Judge score, with the task file [`code-judge/songthrush-r6.yaml`](code-judge/songthrush-r6.yaml)

## Notes

(write here)
