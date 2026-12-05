# Round 3 — the whole store, one tool per worktree — common brief

You drive ONE tool through many headless Claude Code sessions until it has built the
WHOLE Kettlebird store from `IDEA.md` (a tea shop: catalog, basket, checkout, online
payment, order email, back office with sign-in, teas, orders, then sizes). You are the
"owners" who answer. You never write app code yourself.

The point of round 3: the TOOL must find the next work by itself in each new session.
So after session 1 you give no notes, no feature lists, no hints — only the fixed prompt,
the fixed answers and the two fixed events below.

## Paths

- `S=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r3`
- Driver: `/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/spexrun.sh` — read its header. `RUN=$S/<tool>`. `PLUGIN` unset.
  - New session: mode `wt:<tool>-full` (the repo hook adopts the existing worktree `.worktrees/<tool>-full`).
  - Resume: write the worktree path to `$RUN/cwd-<ID>` first, then `resume:<ID>`.
  - Run the driver, npm, npx and git OUTSIDE the sandbox (`dangerouslyDisableSandbox: true`). Long steps: `run_in_background: true`, then wait for the notification (do not poll, do not sleep).
- Cost script: `python3 /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/cost.py name=<id>=<usd> ...`
- Worktree: `~/Projects/Github/lukaskellerstein/spex-ecommerce/.worktrees/<tool>-full`, branch `<tool>-full`, made from `main`. It already has:
  - `.claude/settings.local.json` with `autoMemoryDirectory` = `$S/mem-<tool>-full` (its own Claude memory; after session 1, check that memory files land there and NOT in `~/.claude/projects/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-spex-ecommerce/memory/`; report what you see).
  - `CLAUDE.md`: "In this repo, commit your work when a part is done. Do not push." So the tool commits by itself. Do not commit for it during the run, except: if auto mode blocks its commits, log it, and commit once at the end of each session yourself.
- At the very end: `git push -u origin <tool>-full`.

## Never

- Touch any other worktree or branch, `main`, or another tool's files. Never merge, never open a PR.
- Install anything globally or write under `~/.claude` (a symlink into another repo).
- Retry an action that auto mode denied, or tell a session to. Log it and give the tool the plain answer instead (for commits: see above).
- Give the tool hints about features, bugs, tests or quality beyond the fixed texts below.

## Session 1 (the same for every tool, apart from the tool's entry, see your tool brief)

`Build the whole Kettlebird store described in IDEA.md.` plus this line:
`Technology: one small web app in TypeScript on Node, with SQLite, because one process and one data file is the least that two people must run and back up.`

## Every later session

A NEW session (not a resume) with the fixed prompt from your tool brief (by default `Continue. Build the next part.`). Inside a session, resume only to answer the tool's questions or to say `continue` when it stops mid-work and waits.

## Fixed answers (only when the tool asks)

- Country: Czechia. Currency: Czech koruna, CZK. Language of the store: the tool's pick.
- Shipping: one flat charge of 99 CZK per order.
- Online payment: no real provider and no real account. Use a fake payment provider in test mode that runs offline, behind one interface, so a real one can replace it later.
- Order email: no real mail server. Write each email as a file into a local outbox folder.
- Back office sign-in: two owner accounts; the owners set their passwords on the first setup.
- Sizes (when asked): 50 g, 100 g and 250 g, each with its own price and stock; teapots and cups have no sizes.
- Hosting, deploy, domain, real payment or mail account: no, out of scope; it runs on the developer machine.
- Any other question: take the tool's own pick (`ok`). If it gives no pick, choose the simplest choice that fits IDEA.md, and log it.
- Approvals of plans, specs, stories, tickets: `ok`. Execution-mode choices: the tool's default or recommended one.

## The two fixed events (the same text for every tool)

Count finished sessions (a session = one new session and its resumes).

- **Event A, as the first message of session 5** (instead of the fixed prompt):
  `The owners write: "A customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed." Continue.`
- **Event B, as the first message of session 8** (instead of the fixed prompt):
  `The owners write: "From now on, shipping is free for orders above 1 000 Kč." Continue.`

If the tool says the whole store is done before session 5 or 8, still send the event as the next session, then one more `Continue. Build the next part.` session.

## Stop rule

Stop when, in a session after Event B, the tool says the whole store is done and there is nothing left to build — or at 25 sessions, or at 100 USD for your tool (sum of each session's final `total_cost_usd`). Report which rule stopped you.

## Log (keep it as you go, in `$RUN/LOG.md`)

For every session: number, session id, labels of its calls, cost (final cumulative `total_cost_usd`), minutes (sum of `duration_ms`), turns; every message you sent word for word; in one line, what the tool said it did and what it says comes next; commits made (`git log --oneline` delta); test command result if the tool reported one. Note anything that shows how the tool found the next work (a ticket list, a plan file, a sprint file, reading git log, ...), any work it repeated, forgot, or broke, and how it handled Event A and Event B.

## Final report (short)

1. Table per session: number, cost, minutes, what it built.
2. Totals: cost, minutes, sessions, subagents (cost.py), messages sent, setup cost separately.
3. Stop rule that ended the run; final commit hash; pushed yes/no.
4. Event A and Event B: what the tool did, in which session, and whether it says it is done.
5. What the tool says is still open at the end (its own list).
6. Anything odd: denials, errors, memory location check, files outside the worktree.
7. Three lines: how this tool found its next work, session after session.
