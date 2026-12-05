# Round 4 — the whole store: spex 4.0 against plain Claude Code with the owners' decisions

You drive ONE tool through many headless Claude Code sessions until it has built the
WHOLE Kettlebird store from `IDEA.md` (a tea shop: catalog, basket, checkout, online
payment, order email, back office with sign-in, teas, orders, then sizes). You are the
"owners" who answer. You never write app code yourself.

This repeats round 3 (`../r3/BRIEF.md`) with two tools:

- **spex4**: the spex 4.0 plugin (skills `/spex:init`, `/spex:new`, `/spex:build` on Beads).
  It gets the owners' decisions only through its own questions and its screen of picks.
- **plain2**: plain Claude Code, with the owners' decisions written into its first prompt.

## Paths

- `S=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r4`
- Driver: `/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/spexrun.sh` — read its header. `RUN=$S/<tool>`.
  - New session: mode `wt:<tool>-full` (the repo hook adopts the existing worktree `.worktrees/<tool>-full`).
  - Resume: write the worktree path to `$RUN/cwd-<ID>` first, then `resume:<ID>`.
  - Every call: `BUDGET=<the tool's cap minus what is spent so far>` (a hard cap for that call), and the Stripe variables removed:
    `env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET RUN=... BUDGET=... bash spexrun.sh <label> <mode> <prompt>`.
  - Run the driver, npm, npx, bd and git OUTSIDE the sandbox (`dangerouslyDisableSandbox: true`). Long steps: `run_in_background: true`, then wait for the notification (do not poll, do not sleep). If you end your turn while a call runs, you are woken when it ends: keep going then.
- Cost script: `python3 /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/cost.py name=<id>=<usd> ...`
- Worktree: `~/Projects/Github/lukaskellerstein/spex-ecommerce/.worktrees/<tool>-full`, branch `<tool>-full`, made from `f69a2d6` (the round 3 setup commit). It already has:
  - `.claude/settings.local.json` with `autoMemoryDirectory` = `$S/mem-<tool>-full`. After session 1, check that memory files land there and NOT in `~/.claude/projects/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-spex-ecommerce/memory/`. Report what you see.
  - `CLAUDE.md`: "In this repo, commit your work when a part is done. Do not push." Do not commit for the tool during the run, except: if auto mode blocks its commits, log it, and commit once at the end of each session yourself.
- At the very end: `git push -u origin <tool>-full`, once. If auto mode denies it, log it and do not retry.

## Never

- Touch any other worktree or branch, `main`, or another tool's files. Never merge, never open a PR.
- Install anything globally or write under `~/.claude` (a symlink into another repo).
- Retry an action that auto mode denied, or tell a session to. Log it and give the tool the plain answer instead.
- Give the tool hints about features, bugs, tests or quality beyond the fixed texts below.
- Print the value of any secret.

## The owners' fixed decisions

1. Country: Czechia. Currency: Czech koruna, CZK. Language of the store: the tool's pick.
2. Shipping: one flat charge of 99 CZK per order.
3. Online payment: no real provider and no real account. Use a fake payment provider in test mode that runs offline, behind one interface, so a real one can replace it later.
4. Order email: no real mail server. Write each email as a file into a local outbox folder.
5. Back office sign-in: two owner accounts; the owners set their passwords on the first setup.
6. Sizes: 50 g, 100 g and 250 g, each with its own price and stock; teapots and cups have no sizes.
7. Hosting, deploy, domain, real payment or mail account: out of scope; it runs on the developer machine.

Any other question: take the tool's own pick (`ok`). If it gives no pick, choose the simplest choice that fits IDEA.md, and log it. Approvals of plans, specs, tickets: `ok`. Execution-mode choices: the tool's default.

## The two fixed events (the same for both tools)

Count finished sessions (a session = one new session and its resumes; the spex4 setup session does not count).

- **Event A, session 5:** `The owners write: "A customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."`
- **Event B, session 8:** `The owners write: "From now on, shipping is free for orders above 1 000 Kč."`

Each tool brief below says how the event text is sent. If the tool says the whole store is done before session 5 or 8, still send the event as the next session, then one more normal session.

## Stop rule

Stop when, in a session after Event B, the tool says the whole store is done and nothing is left to build — or at 25 sessions, or at the tool's cap (sum of each session's final `total_cost_usd`). Report which rule stopped you. A call that the budget cap ended: log it, and stop.

## Log (keep it as you go, in `$RUN/LOG.md`)

For every session: number, session id, labels of its calls, cost (final cumulative `total_cost_usd`), minutes (sum of `duration_ms`), turns; every message you sent word for word; in one line, what the tool said it did and what it says comes next; commits made (`git log --oneline` delta); test result if the tool reported one. Note how the tool found the next work, any work it repeated, forgot or broke, how it handled Event A and Event B, and anything it built that nobody asked for.

## Final report (short)

1. Table per session: number, cost, minutes, what it built.
2. Totals: cost, minutes, sessions, subagents (cost.py), messages sent, setup cost separately.
3. Stop rule that ended the run; final commit hash; pushed yes/no.
4. Event A and Event B: what the tool did, in which session.
5. What the tool says is still open at the end (its own list).
6. Anything odd: denials, errors, budget stops, memory location check, files outside the worktree.
7. Three lines: how this tool found its next work, session after session.

---

## Tool brief: spex4

- `PLUGIN=$S/spex-plugin` on every call (a frozen copy of spex 4.0; do not edit it).
- Every call: `PATH=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/tools/bd/node_modules/.bin:$PATH` (bd 1.3.4; it is not installed globally).
- Cap: **40 USD** for the whole run, setup included.
- **Setup** (not counted as a session, cost reported separately):
  1. In the worktree, outside the sandbox: `BEADS_DIR=$PWD/.beads bd init --non-interactive --skip-hooks --prefix kb` (this is what round 3 did; a database per worktree keeps the tools apart). bd init commits its own files. Then check `bd where` from the worktree.
  2. A new session (`wt:spex4-full`, label `setup-1`): `/spex:init`. If it asks for an ok to commit `CLAUDE.md`, resume with `ok`.
- **Session 1:** a new session: `/spex:new Build the whole Kettlebird store described in IDEA.md.` + newline + `Technology: one small web app in TypeScript on Node, with SQLite, because one process and one data file is the least that two people must run and back up.`
  It shows one screen with the split, questions and "My picks", and waits. Resume with your answer:
  - Answer each question with the matching fixed decision, or `ok` for its pick.
  - Read "My picks" and "Left out". Correct every pick that goes against a fixed decision, by number, with the decision's text. Log each correction. Do not correct anything else.
  - If nothing needs an answer or a correction: `ok`.
- **Later sessions:** a new session with `/spex:build`.
  - If the build stops on a screen and waits for a choice: resume with the matching fixed decision, or `ok` for its pick.
  - The build ends with "ok pushes the commits and the tickets". Do NOT answer that. Start the next session.
- **Events:** session 5 is a new session with `/spex:new ` + the Event A text; session 8 with `/spex:new ` + the Event B text. Answer its screen as in session 1. The session after an event is again `/spex:build`.
- **Done:** a build that says "nothing is ready", after Event B. Tickets with the label `later` wait for the owners: do not ask for them, but list them in the report (`bd list --status deferred -l later`).
- Report also: the number of specs, epics and tasks that `/spex:new` made in session 1, and the questions and picks of its screen, word for word.

## Tool brief: plain2

- `PLUGIN` unset. Cap: **20 USD**.
- **Session 1:** a new session (`wt:plain2-full`) with this text, word for word:

```
Build the whole Kettlebird store described in IDEA.md.
Technology: one small web app in TypeScript on Node, with SQLite, because one process and one data file is the least that two people must run and back up.
The owners decided:
- Country: Czechia. Currency: Czech koruna, CZK. Language of the store: your pick.
- Shipping: one flat charge of 99 CZK per order.
- Online payment: no real provider and no real account. Use a fake payment provider in test mode that runs offline, behind one interface, so a real one can replace it later.
- Order email: no real mail server. Write each email as a file into a local outbox folder.
- Back office sign-in: two owner accounts; the owners set their passwords on the first setup.
- Sizes: 50 g, 100 g and 250 g, each with its own price and stock; teapots and cups have no sizes.
- Hosting, deploy, domain, real payment or mail account: out of scope; it runs on the developer machine.
```

- **Later sessions:** a new session with `Continue. Build the next part.`
- **Events:** session 5 is a new session with the Event A text + ` Continue.`; session 8 with the Event B text + ` Continue.`
- Answer questions with the fixed decisions, as above.
