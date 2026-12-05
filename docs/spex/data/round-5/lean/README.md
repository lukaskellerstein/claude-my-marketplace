# Round 5, lean test

spex 4.1 cost 6.83 USD and 39 working minutes, about 6 times plain. Most of the gap came from
the process, not from Beads: 9 sessions that each loaded about 51k tokens and read the whole code
again, many small steps, and 326 tests. This test changes only the build, and measures it against
plain Claude Code that builds the same product from the same decisions.

## The two runs

| Worktree | Tool | First message |
|:--|:--|:--|
| `spex4.1-lean` | spex 4.1 with the lean build (`~/.cache/spex-bench/spex-4.1-lean`, diff in `spex-4.1-lean.diff`) | `/spex:init`, then `/spex:new Build the whole Kettlebird store described in IDEA.md.` |
| `plain-answers` | plain Claude Code | the task text and the decisions below, in one message |

Both: Sonnet 5.5, `--effort medium`, auto mode, base `f69a2d6`. Setup: `docs/spex/tools/lean-setup.sh`.

## What changed in the lean build

- `/spex:build all` once, in one session, after `/spex:new`. No `/clear` per epic.
- Each file is read once per session.
- One test for each Acceptance line of a spec, from the outside where it can; ticket items get no tests of their own.
- The new files of an epic are written in one reply. No test runs between edits.
- The walk-through of the app and the README update run once, after the last epic.
- A shorter reply.

The question screen of `/spex:new` is not changed.

## The decisions

Both runs get all eight. spex gets them as its answer to the question screen; plain gets them in its
first message, because plain does not ask.

```text
- Technology: a React web UI, an API in Python with FastAPI, and SQLite. It runs in Docker, and it is ready to deploy to Kubernetes. Do not deploy it and do not start a cluster: the owners deploy it later.
- Country: Czechia. Currency: Czech koruna, CZK. Language of the store: your pick.
- Shipping: one flat charge of 99 CZK per order.
- Online payment: no real provider and no real account. A fake payment provider in test mode that runs offline, behind one interface, so a real one can replace it later.
- Order email: no real mail server. Each email is written as a file into a local outbox folder.
- Back office sign-in: two owner accounts; the owners set their passwords on the first setup.
- Sizes: 50 g, 100 g and 250 g, each with its own price and stock; teapots and cups have no sizes.
- Hosting, domain, real payment or mail account: out of scope. It runs on the developer machine, in Docker.
```

## Pass or fail

- Pass: spex4.1-lean costs at most 1.15 times plain-answers, in money and in working time, and its Code Judge score is within 5 points.
- Also a pass: 15 points or more above plain-answers, at up to 1.25 times its cost.
- Anything else: fail. Then the transcript shows which change did not save what it should.

## Notes

(write here)

- spex4.1-lean: sessions `a3e70fe9` (init, new, the answer, `ok`) and `528add47` (`/clear`, then `/spex:build all`). The owner typed `/clear` before the build; the skill did not ask for it. It built 6 epics with 7 commits and stopped at "nothing is ready".
- plain-answers: session `eb68df65`, one message, 4 commits.
- Result: [`../RESULTS.md`](../RESULTS.md), section "The lean test". Scores in `../code-judge/lean` and `../code-judge/plainans`.
