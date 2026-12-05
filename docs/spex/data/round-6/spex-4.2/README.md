# spex 4.2: a build that differs from the plan

spex 4.2 is spex 4.1 lean plus one rule. The frozen copy is at `~/.cache/spex-bench/spex-4.2`,
and [`spex-4.2.diff`](spex-4.2.diff) holds every change against 4.1 lean (three skills, about
620 words more). Decided with the owner on 2026-12-03.

## The question

A plan is written before the build. During the build, some things turn out differently: a
detail that the plan does not say, a ticket that cannot be built as it says, or earlier code
that must change. What does the build do, so that the later epics still come out right?

## The rule

The plan (the specs and the tickets) stays as written. One file, `specs/CHANGES.md`, lists what
the build made differently.

1. At the start of each epic, read `specs/CHANGES.md`. A line beats the text of a ticket. It
   never beats the spec.
2. When the build differs from the plan, and it shows outside the epic's own code (a
   behaviour, data, an event, an API, a rule): add one line.
   `<ticket id> · now: <what is true> · was: <what the plan said, or "not said"> · why: <the reason, or "follows <ticket id>">`
3. A ticket that follows a line says so in its close reason: `Followed <ticket id>.` A ticket
   that a line made needless is closed with `not needed: follows <ticket id>`.
4. An Acceptance line, the person's words or a Decision of the spec cannot hold: stop and ask.
5. When no ticket is open any more: each line that is still true moves into the Decisions of
   the spec that it shapes, marked `(build, <ticket id>)`, and the file is deleted.

A chain of changes needs no rule of its own. A change that a line forces is itself a build
that differs from the plan, so it gets its own line, with `why: follows <ticket id>`.

A change is named by the ticket that made it. A ticket id never changes and never repeats, so
the link still works after the file is deleted.

## Where the full picture is kept

| Part | Where | How to see it |
|:--|:--|:--|
| The ticket as planned | Beads: the build never rewrites a ticket | `bd show <id>` |
| An older text of a ticket | Beads history, old and new value | `bd history <id> --events` |
| What changed, from what, and why | the line: in `specs/CHANGES.md`, later in the spec's Decisions | `grep -rn "<id>" specs/` |
| What was built | the close reason and the commit of the epic | `bd show <id>`, `git show` |
| The file after its end | git | `git log -p -- specs/CHANGES.md` |

## What other tools do (read in their source on 2026-12-03)

| Source | What it writes on a difference | Who reads it, and when | Rewrites later tasks? |
|:--|:--|:--|:--|
| Superpowers 7.0.2 | a `Ruling:` line in one ledger file | later tasks that use that interface | no |
| BMAD 7 | a change log in the ticket's plan file | the next ticket, before it plans | only a person (REPLAN) |
| GSD | "Deviations from Plan" in a summary file | the planner of the next phase | no |
| Anthropic's long-running harness | a progress file and git commits | every session, as its first step | no, the feature list is frozen |
| Beads 1.3.4 | a fact, with `bd remember` | every session, through `bd prime` | no |
| spec-kit 1.2.5 | nothing during the build | nobody | `converge` adds tasks after the build |
| OpenSpec | nothing: it pauses and asks | nobody | only a person |

Three things repeat: no tool rewrites later tasks by itself; the tools that do long work write
a change down once and read it before the next piece of work; and the builder cannot move the
goal (the spec, the intent block, the feature list).

Two facts about spex itself shaped the rule:

- A spex ticket holds the goal, not the code. In the round 5 lean run, 25 of 26 tasks name no
  path, endpoint, table or field (a text search). So a ticket does not go out of date, and
  nothing needs a rewrite.
- spex 4.1 already wrote its build decisions, into the Decisions of the spec of the epic it
  built. A later epic reads only its own spec, so it did not see them.

## The test (2026-12-03)

A test of the rule, not a benchmark. `docs/spex/tools/rule-test-setup.sh` makes a small repo
with a planted plan: three specs, three epics, and ticket texts that are wrong on purpose
(the seed is in [`rule-test/`](rule-test/)).

- `rt-11` says the event holds an integer `lesson_id`. Acceptance A2 of 001 needs the reference
  `T1-0042`.
- `rt-21` says `list_credits` returns an integer `lesson_id`. After `rt-11`, the event holds
  no such number.
- `rt-31` says the invoice looks a lesson up by its integer id.
- `rt-22` makes a text key from the integer id. After `rt-11` it is needless.

Each epic was built in a session of its own (`/spex:build`, Sonnet 5.5, effort medium, auto
mode), so a later epic knew the earlier changes only from the files.

| Session | Epic | Cost (the CLI's number) | Turns | Time |
|:--|:--|:--|:--|:--|
| 1 | 001 Cancel a lesson | 0.29 USD | 12 | 43 s |
| 2 | 002 Credits | 0.23 USD | 5 | 37 s |
| 3 | 003 Term invoice | 0.24 USD | 9 | 37 s |
| | total | 0.76 USD | 26 | about 2 min |

`docs/spex/tools/rule-test-check.py`: 14 of 14 checks pass.

- Epic 1 wrote three lines. The first: the event has `ref`, `family_id` and `value_czk`, and
  no `lesson_id`, because A2 of 001 needs it.
- Epic 2 wrote two lines. The first says `why: follows rt-11`: the chain is on record. The
  second is a choice that the plan did not say (`credits.start()` must be called once), which
  epic 3 then used.
- Epic 3 wrote one line, with `why: follows rt-21`.
- Close reasons: `rt-21` ends with `Followed rt-11.`, `rt-31` with
  `Followed rt-11. Followed rt-12. Followed rt-21.`, and `rt-22` is `not needed: follows rt-11`.
- At the end, the six lines are in the Decisions of the three specs, the file is deleted in the
  commit `spex: build decisions into the specs`, and nothing else in a spec changed. No ticket
  description was rewritten.
- The 9 tests of the repo pass. A probe from outside agrees: two lessons with the number 42 in
  two terms give two credits, and each term's invoice shows only its own.

## Limits

- The plan was planted. Real spex tickets hold almost no code detail, so most lines of a real
  run will be of the kind "the plan did not say".
- No session was compacted, so "read the file again at the start of every epic" was not put
  under that stress.
- There was no run without the rule on the same plan, so the cost of the rule alone is not
  measured. A line can be long: the longest here has about 50 words.
- One run is one sample.
- The way from a change forward to every ticket that followed it has no ready command:
  `bd search` does not look in close reasons. It needs a search over `bd list --all --json`.
