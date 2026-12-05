# Round 2 — common brief for each tool driver

You drive ONE coding tool through headless Claude Code sessions on the test repo
`~/Projects/Github/lukaskellerstein/spex-ecommerce` (Kettlebird, a tea shop; idea in
`IDEA.md`). The goal is a fair measurement of cost, time and result against round 1
(spex, spec-kit, BMAD). You are the "person" who answers the tool. You do not write the
app code yourself, ever.

## Paths

- Scratch root: `S=/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2`
- Notes (the input, verbatim): `$S/note-001.md`, `$S/note-002.md`, `$S/note-003.md`
- Driver: `/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/spexrun.sh` — read its header first.
  - Set `RUN=$S/<tool>` (make the folder). Leave `PLUGIN` unset unless your tool brief says so.
  - `wt:<tool>/001-store-catalog` starts a new session in that worktree (the repo hook adopts an existing worktree folder).
  - Before each `resume:ID`, write the worktree path to `$RUN/cwd-<ID>`.
  - Run the driver, git push, npm and npx OUTSIDE the sandbox (`dangerouslyDisableSandbox: true`); a nested `claude -p` needs it. Use timeout 600000 and, for long build steps, `run_in_background: true` and wait for the notification.
- Cost script: `python3 /Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/lean/tools/cost.py name=<session id>=<usd> ...` (agents, tokens, time per session).

## Worktrees and branches

- 001 worktree already exists: `.worktrees/<tool>/001-store-catalog` on branch `<tool>/001-store-catalog`, made from `main`.
- For 002: `git worktree add .worktrees/<tool>/002-basket -b <tool>/002-basket <tool>/001-store-catalog` (outside the sandbox), then `npm ci` if a package-lock exists. 003 (only if your brief says so) likewise from 002.
- Commits: one setup commit (tool install files) if the tool adds any, then one commit per spec with everything the tool made. If the tool commits by itself, fine; commit what is left. Push each branch: `git push -u origin <branch>`. If a git lock or config lock error appears (other drivers run in parallel), wait a few seconds and retry.
- NEVER touch: `main`, any branch or worktree of another tool, `run/*`, `speckit/*`, `bmad/*`, `spex/*`. Never merge into main, never open a PR.
- Never install anything globally and never write under `~/.claude` (it is a symlink into another repo). Tool installs go into the worktree (project scope) or into `$S/tools`.

## The same input for every tool

1. Spec 001: the full text of `note-001.md`, plus this line (it is in every tool's 001 prompt):
   `Technology, from the note: one small web app in TypeScript on Node, with SQLite, because one process and one data file is the least that two people must run and back up.`
2. Spec 002: the full text of `note-002.md`, in a NEW session in the 002 worktree. It builds on the tool's own 001 code.
3. Spec 003 (only if your brief says so): `note-003.md`, new session, 003 worktree.

Put the note into the tool's natural entry command (your tool brief names it). Do not add any other requirement, hint or quality demand. No "write tests", no "make it pretty" — only what the tool itself asks for.

## The same answers for every tool

When the tool asks something, answer only with these rules:

- Country: Czechia. Currency: Czech koruna, CZK.
- Shipping charge (003): one flat charge of 99 CZK per order.
- Weight or pack question (if asked): loose tea, priced per 100 g pack.
- Any other question or choice: take the tool's own pick or recommendation ("ok"). If the tool gives no pick, choose the simplest choice that fits the note, and log it.
- Approval of a spec, plan, design or task list: "ok".
- A choice of execution mode (subagents, parallel, inline, ...): take the tool's default or recommended one.
- Hosting, deploy, domain, PR, merge: no — out of scope, this runs on the developer machine.
- Models: everything on Opus 5.5 (the session default). If the tool has its own model config (profiles, tiers), set it so every agent uses Opus 5.5, and log that.
- If the tool stops and waits with no question (for example "say continue"), answer "continue".
- If the tool says it is done with the spec, stop. Do not ask it for more.

Log every message you send, word for word, with its label.

## Limits

- Hard cap: 40 USD for your tool in total (sum of `total_cost_usd`). If a single spec passes 20 USD, stop and report.
- If the tool breaks (install fails, a command is missing), try one obvious fix, log it, and report. Do not work around the tool by doing its job.

## What to report at the end (short, as a table plus bullets)

- Per session: label, session id, cost (USD, `total_cost_usd`), minutes (`duration_ms`), turns.
- Per spec: total cost, total minutes (sum of session durations), number of subagents (from cost.py), number of messages you sent.
- Setup cost (not counted in the spec totals).
- Branch names and final commit hashes, pushed yes/no.
- Every question the tool asked and your answer.
- Anything odd: errors, workarounds, steps the tool skipped, files it wrote outside the worktree.
- A 3-line note on what the tool's process looked like (steps, artifacts it wrote).
