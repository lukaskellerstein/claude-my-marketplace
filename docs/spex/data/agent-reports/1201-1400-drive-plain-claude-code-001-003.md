# Drive plain Claude Code 001-003

- finished: 2026-12-01 14:00
- model: claude-opus-5-5
- transcript: agent-a4dc854a0ff28fc42.jsonl

## Brief

```text
Read and follow the common brief: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/BRIEF.md . It has the paths, rules, fixed answers, limits and the report format.

Your tool: **plain Claude Code, no kit** — the control group. Tool name for branches and RUN: `plain`. Specs: **001, 002 and 003** (003 from `note-003.md`), each in a NEW session.

- No setup, no plugin, no install. `PLUGIN` unset.
- Entry for each spec, in a new session: only the note (001: plus the technology line), followed by exactly: `Build this.` Nothing else.
- Answer any question by the brief's rules until Claude says it is done. If it ends without a question and the work looks finished, stop.
- When done, report as the brief says.
```

## Report

## Round 2 · tool `plain` (Claude Code with no kit) · specs 001, 002 and 003

All three specs are built, committed and pushed. The total cost is **12.08 USD**, well under the 40 USD cap. No setup was needed, so the setup cost is 0. Each spec ran in its own new session in its own worktree. Every session ended with questions that came with a pick, and after my answer each one said it was done.

### Per session (`total_cost_usd` adds up over a session, so the USD column shows each call's share)

| label | session id | USD | min | turns |
|---|---|---|---|---|
| 001-build | cd050fbe-db79-485d-83af-3d3f863075be | 3.29 | 10.9 | 85 |
| 001-answer1 | same | +0.74 (4.03 in total) | 1.6 | 19 |
| 001-answer2 | same | +0.08 (4.11 in total) | 0.1 | 2 |
| 002-build | 07bbbf0a-3a5f-449c-8715-1da0a182cd51 | 3.84 | 11.9 | 60 |
| 002-answer1 | same | +0.34 (4.18 in total) | 0.6 | 9 |
| 003-build | 909bdbf5-9059-4480-b34d-5ebee98d3e2b | 3.51 | 9.8 | 61 |
| 003-answer1 | same | +0.28 (3.79 in total) | 0.5 | 7 |

### Per spec

| spec | USD | min (sum of durations) | subagents (cost.py) | messages I sent |
|---|---|---|---|---|
| 001 | 4.11 | 12.6 | 0 | 3 (the build prompt and 2 answers) |
| 002 | 4.18 | 12.5 | 1 (web-fetch, 0.18 USD) | 2 |
| 003 | 3.79 | 10.3 | 0 | 2 |
| **Total** | **12.08** | **35.4** | 1 | 7 |

### Branches (all pushed)
- `plain/001-store-catalog` at `05d022c`
- `plain/002-basket` at `3999f23`, made from 001
- `plain/003-checkout` at `89e28b3`, made from 002
- There is one commit per spec, and I made each one. The tool never commits by itself.

### Questions and my answers
- **001, question 1:** Can the prices stay in EUR as a placeholder (A), or do I name the country now (B)? Its pick was A, but the brief fixes the country. I answered "B. Country: Czechia. Currency: Czech koruna, CZK."
- **001, question 2:** Do the store texts stay in English for now? Its pick was yes, so I answered "ok".
- **002, question 1:** Can the basket cookie go from 400 days down to 2 hours, so the store needs no EU cookie consent? Its pick was A (2 hours), so I answered "ok".
- **002, question 2:** Is it fine that the basket shows the real stock number ("We have only 5")? Its pick was yes. My single "ok" covered both 002 questions.
- **003, question 1:** Can the shipping charge stay at 99 Kč? This was its own pick, and it matches the brief's fixed answer.
- **003, question 2:** Does a saved order take its items out of stock before there is any payment? Its pick was yes. My single "ok" covered both 003 questions.
- Every message is logged word for word in `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/r2/plain/messages.log`.

### Odd things to know
- **The tool writes memory outside the worktree, and the other tools can read it.** It wrote several memory notes to `~/.claude/projects/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-spex-ecommerce/memory/`:
  - `kettlebird-country-czechia-czk.md`
  - `kettlebird-no-long-lived-cookies.md`
  - `kettlebird-checkout-decisions.md`
  - probably `playwright-needs-sandbox-off.md`
  - `MEMORY.md`, its index

  Sessions in all worktrees use this folder, not one per worktree, and the gsd driver's note (`gsd-commits-by-hand.md`) is already in it. So the other tools running in parallel can see answers they never asked for (Czechia, CZK, 99 Kč, the 2-hour cookie), and that can skew the comparison. I left the files alone, because the brief forbids writing under `~/.claude`. You should decide whether to clean them up before the next runs.
- **The browser tests run only outside the sandbox.** Chromium cannot start inside it (`Permission denied (1100)`). The tool ran its Playwright tests outside the sandbox by itself.
- **No errors and no workarounds.** I ran `npm ci` in the 002 and 003 worktrees.
- **It never committed.** Each session ended with "Nothing is committed."

### What its process looked like
- Each spec went in one pass with no written spec, plan or task list. It went straight from the note to code, then to unit tests (`node:test`) and Playwright tests on desktop and phone, its own screenshot checks, and README updates.
- It ended each spec with a report in the same layout every time: QUESTIONS with a pick, then WARNINGS, PROBLEMS, DONE and DETAIL.
- The work it left in the repo:
  - code under `src/`, `migrations/`, `seed/`, `public/`, `scripts/` and `tests/`
  - a 001 store with no runtime packages, using Node 26's built-in TypeScript and SQLite
  - 138 unit tests and 36 browser tests by the end of 003
  - its decisions saved in the memory notes above, not in files in the repo
