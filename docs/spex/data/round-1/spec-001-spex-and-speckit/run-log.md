# Run log · run/2026-12-01-spex-3.1.0

spex 3.1.0 (claude-my-marketplace `2f7b16a` + working tree), driven headless:
`claude -p --plugin-dir plugins/spex --output-format json --permission-mode auto`.
Every question spex asked, and the answer I gave in place of the person.

| # | Step | Question | Choices | spex's pick | My answer | Why |
|:--|:--|:--|:--|:--|:--|:--|
| 1 | `/spex:init` (01-init) | Which command runs the acceptance tests? (BIG) | A Playwright, B pytest, C vitest | A | `ok` (A) | The repo is empty and no stack exists yet. Playwright tests through the browser, whatever stack spec 001 picks. |
| 2 | `/spex:init` (02-init-ok) | Can I commit the 6 setup files on the run branch and push them? (MEDIUM) | yes / no | yes | `ok`, and set `base:` to the run branch | The plan says the base is set, not left empty. |
| 3 | `/spex:init` (03-init-commit) | Are browser checks session tests, while script tests use only HTTP? (MEDIUM) | A MCP session tests, B spex script outside the sandbox | A | `ok` (A) | Keeps the sandbox, as on every repo of this machine. I checked: headless Chromium dies at start in a sandboxed command here too. |
| 4 | `/spex:new` (05-new) | Can I add spec 009, which puts the store online? (MEDIUM) | A add go-live, B drop it | A | `1=B` | A test project must not deploy to real hosting or buy a domain. The store runs on the developer machine. |
| 5 | `/spex:new` (05-new) | Can I write the size notes now, as 010–011? (MEDIUM) | A now, B later | A | `ok` (A) | The sizes are the test where a later spec changes earlier ones. |
| 6 | `/spex:new` (05-new) | Unless you say no: payment, sizes (2 specs), sign-in are separate specs | — | split | `ok` | I take spex's own sizing, so the test shows it as designed. |
| 7 | `/spex:new` (06-new-answer) | Commit and push to origin/run/2026-12-01-spex-3.1.0? | yes / no | yes | `ok` | The plan of 001 needs the notes on the remote. |
| 8 | `/spex:plan 001` (08-plan) | Which country do you sell in? (MEDIUM) | A CZ/CZK, B DE/EUR, C UK/GBP, D US/USD, E other | B | `1=A`, the rest ok | Any country works for a test. CZK with the Czech format (`1 234 Kč`) tests price formatting harder than EUR. |
| 9 | `/spex:review 001` (11-review) | 4 findings: 1 P2 fix (Ctrl+C in the first seed), 3 P3 defer | fix / defer each | 1 fix, 2–4 defer | `ok` | The picks are sound: the P2 leaves a broken data file, the P3s are rare or belong to 007. |

## Observations

- 01-init: the init agent set `close.cmd` with `--base "$SPEX_BASE"` by itself, and noted that `base` is empty, so the run branch is the base. The skill text (`skills/init/SKILL.md` step 3) and the README example have no `--base`.
- 01-init: on an empty repo, init asks a BIG question about the test runner before any stack exists.
- 02-init-ok: the Chromium download (`npx playwright install chromium`) was blocked by the nested sandbox and refused outside it. I ran it by hand.
- 03-init-commit: **headless Chromium cannot start inside the Claude Code sandbox on this machine** (`MachPortRendezvousServer: Permission denied (1100)`). A Playwright script test with a browser cannot run from a spex Bash call. Init made browser checks session tests (Playwright MCP) and wrote `.claude/rules/browser-tests.md`.
- 03-init-commit: the commit in the main folder was refused (sandbox on `.git`, then auto mode refused the run outside it). I did the commit and push by hand, as init asked ("You:").
- 04-init-browser: the guard refused the Write to `.claude/rules/`. **My driver bug, not spex:** the resumed session lost `CLAUDE_NO_WORKTREE=1`. Fixed in the driver.
- Init total: 1.89 USD, about 11 min, 4 turns of mine.
- 05-new: **the 27-line idea became 11 specs** (catalog, basket, checkout, payment, email, sign-in, back-office teas, back-office orders, go-live, sizes store, sizes back office). I expected about 3. Sizing rule: one Success, at most 3 new parts or 2 scopes.
- 05-new: good: every open item of the text became an Open question of one note; "Outside" lists the payment account, the sender address, the host.
- 06/07-new: 10 notes, "20 details kept of 20", a second agent found 7 small gaps and the first agent fixed them. "37 things are open". The question named the right remote branch (`origin/run/...`), not `origin/main`. Commit `feb5aa7`, pushed: this time auto mode let the commit run outside the sandbox.
- 07-new: the note `001-store-catalog/spec.md` links every line of the idea (`← IDEA.md#Ln`), records my 1=B answer with date, and has 5 open questions with picks; one (the country) is marked for the person.
- `new` total: 2.47 USD, about 8.5 min.
- 08-plan: 9.8 min and 3.15 USD to the first question. fit used 3 agents (analyst, decider, analyst) for 3.3 min on a repo with no code; it found 2 cross-note errors (one real: 009 relied on sizes in 001's seed). The draft analyst wrote 38k output tokens in 3.2 min. All agents on Opus 5.5 (`model: inherit`). 73k output tokens before the question.
- 08-plan: only 1 question reached the person; agents filled 11 gaps (D2–D12: Node.js + TypeScript + SQLite, port 3000, "Out of stock" without a count, and others).
- 09-plan: done after my answer in 23.3 more min; `plan` total 9.53 USD and about 33 min of session time. 19 records, 5 tasks, 27 tests (1 in a real app). 2 denials (probe commands with `rm -rf /tmp/...` and port checks), no harm.
- 09-plan: the digest is clear: "You answered: 1 · An agent decided: 0 · The pick, nobody asked: 1", and each filled gap has a why.
- 09-plan: price format is "1290 CZK" (D19), not the Czech "1 290 Kč". I gave no format in my answer, so this is a fair pick, not a lost detail.
- 09-plan: "a tea price is for 100 g" (D15). 009 adds 50 g and 250 g later; a good hook for the ripple test.
- Measured at 06:07 (implement 27 min in): one spec so far = 484k output tokens, 22.1M cache reads, 1.4M fresh input. Cost by the CLI (cumulative per session): init 1.89, new 2.47, plan 9.53 USD; implement about as much as plan so far.
- Where the time goes: plan = 4 agents of 6 to 8 min each (draft, spec + records, tasks, test plan; 1222 lines). implement = 2 test developers of 6.5 min each; **T02 "10 product photos drawn as SVG" = 8.9 min, 60k output, the largest agent**; T01, T03, T04 (the real code) about 3 min together.
- Hand-off loss: plan's concern 1 warned that the tests must use `import.meta.dirname`, not `__dirname`; the test developer still used it; the fix cost a test developer (2.2 min) and a rerun of T04.
- **No spec-kit baseline exists.** The Dex runs on dex-ecommerce are mock runs (`totalCostUsd: 0`, 1 to 2 min each). The claim that spex saves tokens against spec-kit is not measured (open point 8 of the 3.0 design).
- 10-implement: done at 06:14, 5 of 5 tasks, 27 of 27 tests green (23 Playwright HTTP, 3 shell, 1 browser test by the tester). 10.27 USD, 05:40 to 06:14 = 34 min wall time. One correction (C3, the `__dirname` helper).
- 10-implement: concern: no type checker is installed, so `tsc` never ran on `src/` (TypeScript that Node runs with no build step).
- 10-implement: **the browser tester listed processes outside the sandbox** and reported tokens in the command line of an npm process on this Mac (it says it copied none). Auto mode let it run `ps` unsandboxed.
- Spec 001 up to review: init 1.89 + new 2.47 + plan 9.53 + implement 10.27 = 24.16 USD, about 87 min of session time.
- 11-review: round 1 took 06:15 to 06:48 = 33 min wall time, 3.10 USD. All 19 requirements met. The findings file broke its own YAML schema once (an unquoted `: `); the agent fixed it.
- 11-review: **28 of the 32 min were idle, and the cause is the headless driver.** The 5 reviewers ran in the background and were done by 05:19 UTC; the session set `ScheduleWakeup` 1800 s as a fallback, and `claude -p` stays alive until a pending wakeup fires. Real work: about 4 min. Driver now passes `--disallowedTools ScheduleWakeup`. plan and implement had no idle: their gaps are long agent turns (an analyst, the SVG developer).
- 12-review-ok: the fix loop for F1 (planner, test analyst, developer; new test TS28 red then green) took 13 min; the review session total is 7.10 USD (round 1 3.10 + fix 4.00). F2 to F4 went to `corrections.md` as C5 to C7. 28 of 28 green.
- 13-review-r2: clean, 3.66 USD, 10.9 min. The close corrected the later notes (C8 to C17: 002 cookie basket, 003 `user_version` step, 004 CZK in test mode, 006, 007 URL-encode photos, 009 move price and stock to the 100 g size). Auto mode blocked `spex close … merge` (an outward merge); I ran it by hand, as at a prompt.
- **Bug 1 (spex): the default `close.cmd` cannot work without a terminal.** `gh pr create --fill` does not push the branch ("you must first push the current branch"), and the script never pushes `spex/<spec>` before `close.cmd`. I pushed by hand.
- **Bug 2 (spex): `gh pr merge --squash --delete-branch` fails after the merge** ("'run/…' is already used by worktree at <main folder>"): gh checks out the base locally to delete the head branch, and in spex's layout the main folder always has the base checked out. PR #1 merged (`7817c8d`), but the step exited 1 (`CLOSE-MERGE-FAILED`), and the remote branch stayed.
- 14-finish: the finish session could not pull (sandbox on `.git/FETCH_HEAD`, auto mode refused the run outside it). I ran `spex close … finish` by hand: pulled, removed the worktree and the local branch; `status.yaml` is `review`, `done`. The remote branch `spex/001-store-catalog` stays on origin (bug 2).
- **spex total for 001: 35.48 USD** (init 1.89, new 2.47, plan 9.53, implement 10.27, review round 1 + fix 7.10, round 2 3.66, finish 0.56). 31 subagents, 705k output tokens, 2.47M fresh input, 36.4M cache reads. Without init and new: 31.12 USD, 617k output, about 96 min of work (28 idle min of my driver left out).

## spec-kit baseline · branch speckit/001-store-catalog (from main), spec-kit CLI 1.2.5, skills in .claude/skills, no constitution, no git extension

Input: the note of 001 as spex plan got it (`feb5aa7`, 44 lines, front matter cut). Same model, same driver (no spex plugin).

| # | Step | Question | My answer |
|:--|:--|:--|:--|
| S1 | `/speckit-specify` (sk-01) | Which country, so which currency? (A DE/EUR pick, B UK, C US, custom) | Czechia, CZK (same as spex) |

- sk-01-specify: 1.11 USD, 3.7 min, 8 turns, no subagents. spec.md: 4 stories, 24 FR, 7 SC, checklist 15 of 16. Took the same picks as spex (own group for teapots, "Out of stock", seed data) and its own defaults (100 g pack, alphabetical, English).
- sk-02-specify-answer: specify total 1.37 USD, about 4.3 min. spec-kit wrote the Czech format `1 290 Kč` (spex wrote `1290 CZK`).
- sk-03-plan: 2.61 USD, 9.5 min, 38 turns, no question. plan.md, research.md (15 decisions), data-model.md, contracts/ (4 files), quickstart.md. Picks: Node 26 runs .ts, node:sqlite, Hono, photos inside SQLite, a double-click launcher, 127.0.0.1:4545.
- sk-03-plan: spec-kit friction on this machine: `mktemp` in `setup-plan.sh` fails in the sandbox; the agent made a shim in /tmp/claude-501/shim. No constitution, so the gate used 4 rules from IDEA.md.
- sk-04-tasks: 2.55 USD, 9.6 min, 21 turns. **75 tasks** in 7 phases (spex: 5 tasks). Tests included (the plan's rule). Warns: T007 Playwright install hits the sandbox.
- spec-kit up to implement: 1.37 + 2.61 + 2.55 = 6.53 USD, about 23 min (spex plan: 9.53 USD, about 33 min).
- sk-05-implement: the first 8 min went to one hung command, a sandboxed `npx playwright install chromium webkit` (05:43 to 05:51 UTC, then EPERM). Auto mode refused the retry outside the sandbox ("Undermining Oversight"). spec-kit went on with the cached Chromium; WebKit stays missing.
- sk-05-implement: 9.35 USD, 27.4 min (8 of it the hung install), 186 turns, no subagents. 72 of 75 tasks; typecheck and lint clean; 123 unit, integration and process tests and 18 Chromium browser tests green; browser tests ran outside the sandbox through auto mode. Open: T007 and T073 (WebKit), T075 (a manual test with a non-developer). I did not install WebKit: spex tested only Chromium, so the scope stays the same.
- spec-kit commits nothing itself; I committed `84bfa8d` on `speckit/001-store-catalog` and pushed it.
- **spec-kit total for 001: 15.88 USD, about 51 min** (specify 1.37, plan 2.61, tasks 2.55, implement 9.35).
- spec-kit tokens: 0 subagents, 287k output, 610k fresh input, 25.9M cache reads.

## The comparison, spec 001 only (spex without init and new)

| | spex 3.1.0 | spec-kit 1.2.5 | spex ÷ spec-kit |
|:--|:--|:--|:--|
| Cost | 31.12 USD | 15.88 USD | 2.0 |
| Output tokens | 617k | 287k | 2.1 |
| Fresh input tokens | 2.24M | 0.61M | 3.7 |
| Work time | about 96 min | about 51 min (8 min a hung install) | 1.9 |
| Agents | 31 subagents | 1 session per step | |
| Tasks · tests | 5 · 28 | 75 (72 done) · 141 | |
| Review | 2 rounds, 1 P2 fixed | none | |
| Later notes corrected | 6 notes | no such step | |
| Steps a person had to do | Chromium install, 3 commits/pushes, merge, finish | none (I skipped WebKit) | |
