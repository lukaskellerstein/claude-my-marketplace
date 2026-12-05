
===== 2026-11-07T11:08
My pick: keep the process order you have (tests are written before `implement`, and `spex done` runs them), but close the hole that made T10 manual. A test plan is one field on each record, not a new file. A live scenario gets a real Playwright or API test that the script runs. A task that names a person as an actor fails `spex check`. And `auto: true` in the config is one switch for every skill, so you never pick a command for it.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this plan?

**Context:** In nex step 028, task T10 was approved with the text "Ask Lukas for the go-ahead" and "which Lukas merges" in `tasks.yaml`. No rule flagged it. Its only test skipped without an env var, and the gate counted the skip as a pass. So the run ended with `(a person)`. The plan below assumes my picks in 2 to 4.

1. `requirements.yaml`: `verification.live: [browser, gitlab-api, github-api, cluster]` on a record the real system must prove. Absent means offline.
2. `.spex/config.yaml`: `e2e_dir`, `e2e_cmd`, `app_url`. The script runs `e2e_cmd` for live records, `acceptance_cmd` for the rest.
3. `spex run`: a skipped test is `RUN-SKIP`, never red, never green.
4. `spex check`: `TASK-PERSON` error when `instructions` or `done_when` names a person as an actor ("ask Lukas", "Lukas merges", "by hand").
5. `tasks.yaml`: optional `needs: [GITLAB_TOKEN, "kubectl get nodes"]`. The gate checks them. A missing one is the only `(a person)` left: a credential, given once.
6. Plugin: bundle `@playwright/mcp` as the spex MCP server. `tests`, `implementer`, `reviewer` get a browser.
7. `tests` skill: a live scenario gets a test that does the whole run itself. Push, merge through the API, press through Playwright, read the result. Delete the rule "keep the live run as `done_when`".
8. `implement`: delete the "go-ahead nobody gave" block. The approval of `tasks.yaml` is the yes.
9. `review`: open the app with the browser for a `ui` interface. Screenshots go to `.spex/evidence/`.
10. Auto: every skill reads `auto`. `spex next` prints `auto: on` or `auto: off`. README gets a table "who asks what, and what auto changes".
11. nex: rewrite T10 and `test_028_live_cut.py` to the new shape, as the first real run.

**My pick:** yes.

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · A field on each record, or a new `tests.yaml` per spec?

**Context:** You asked for a test document per spec. The scenarios in `requirements.yaml` already are the test plan: given, when, then, with real values. `spex coverage` maps them to tests by name. What is missing is only "offline or live, and through what".

| Choice | Gives | Costs |
|:--|:--|:--|
| A — `verification.live` field | One source, no drift | Less to read at approval |
| B — new `tests.yaml` | A file a person reads as "the test plan" | Scenarios copied twice, they drift |

**My pick:** A. For the reading part: `spex show <dir> --tests --all` prints the plan as a table at tasks approval.

**More:** ⚪ DETAIL → 2

────────────────────────────────────────

### 3 · Live proof as test code, or as the agent at the browser?

**Context:** A live scenario (press the cut, dev moves on both forges) can be proved two ways.

| Choice | Gives | Costs |
|:--|:--|:--|
| A — Playwright test file, run by `spex run` | Repeatable, CI runs it too, red before the code | Playwright in the repo, `npx playwright install` once |
| B — the agent drives the Playwright MCP, saves evidence | No test code | Not repeatable, no red first, no CI |

**My pick:** A for the proof. The MCP stays for exploring, debugging and review.

**More:** ⚪ DETAIL → 3

────────────────────────────────────────

### 4 · Is the approval of `tasks.yaml` the go-ahead for a live run?

**Context:** Today the implementer stops on "live cluster, money, no undo" and asks. A live task writes `dev` on real playgrounds. With `live:` on the record and `TASK-PERSON` in check, the task you approve says exactly which real systems it touches.

**My pick:** yes. One read at `spex approve tasks`, no ask later.

────────────────────────────────────────

Reply `ok` to take all my picks, or answer by number.

---

## 🟡 WARNINGS

- A live test spends real merges on the playgrounds every time it runs, also in `spex done` and `review`. Read the `live:` lines at tasks approval; that is the one place to say no.
- `@playwright/mcp` needs a browser on the machine. Run `npx playwright install chromium` once, or the first live test fails with "Executable doesn't exist".

---

## ⚪ DETAIL

### For 1 · who writes, who tests, how it starts

| What | Who | When |
|:--|:--|:--|
| Scenarios and `live:` | `requirements` skill; you approve | before `tasks` |
| Test code, offline and live | `tests` skill; `tester` agent fixes one | after tasks approval, before code |
| Runs the tests | the script: `gate`, `run`, `done` | inside `implement`, no person |
| Reads evidence, looks at the UI | `review` skill | after the last task |

The order stays: `new → requirements → approve → tasks → approve → tests → implement → review → archive`. You run nothing to test. `spex done` runs every test of the task and flips the status only on a pass. The gap was only the live kind: the `tests` skill was told to keep a live run as a `done_when` sentence, and the `tasks` skill then gave that sentence to you.

Auto mode today: only `new` and `clarify` read `auto`. `requirements` calls `clarify`, `review` uses the decider. The other skills already say "never ask the user". The one ask left was `implement` step 7, which item 8 removes. So the answer to "for what commands": set `auto: true` once in `.spex/config.yaml`. The word `auto` on a command is only for one run without the config.

Notification is not spex's job. The 15-line reply of each skill is the result. For a long orchestrated `implement`, a Claude Code `Stop` hook or `/loop` can ping you. I left it out of the plan.

### For 2 · why not a third file

`spec.md` is the words, `requirements.yaml` the records, `tasks.yaml` the plan. Each is one source. A `tests.yaml` repeats the scenario text. When a record changes, the copy goes stale, and `spex check` would need a diff rule to catch it. One field cannot drift.

### For 3 · what a live test does

For REQ-028-009 the test: pushes one commit to `develop` on both playgrounds, opens and merges the setup MR through the GitLab API (`PUT /projects/:id/merge_requests/:iid/merge`) and the GitHub API, signs in, presses the cut at `app_url/environments` with Playwright, polls the run record, reads both `dev` heads through the APIs, asserts 120 s or less. Before the code, the route is missing, so the test fails. That is red, not a skip. The `tests` skill never reads the source; the running app and the contracts are the interface it reads, so the Playwright MCP is allowed there.

> Shape: OPTIONS. Why: more than one good way, you must pick.
===== 2026-11-07T11:31
Here is the fuller design. The spec stays two files of truth: `requirements.yaml` says what must be true, `tasks.yaml` says how we build it. A third file, `tests.yaml`, is the proof plan: one test record per scenario and per task, each a `script` the spex script runs or a `session` a tester agent performs in the browser. A new `verify` stage runs all of it after `implement`, and a decider routes every failure to one of three verdicts: the test, the code, or the spec.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this process?

**Context:** Ten stages, three files, four agents. Nothing is built yet.

1. `new` → `spec.md`, the idea in words
2. `requirements` → `requirements.yaml` (clarify and research inside)
3. `approve` → a person reads the records
4. `tasks` → `tasks.yaml`
5. `approve tasks` → a person reads the plan
6. `tests` (new shape) → `tests.yaml`, the proof plan, then tester agents write every `script` test, and each is proved red
7. `implement` → one implementer per task; `spex done` closes it on its own scripts green
8. `verify` (new) → every script again over the whole feature, every `session` performed by a tester, every failure judged: test, code or spec
9. `review` → the diff and the evidence, quality findings only
10. `archive`

A `code` verdict at 8 appends a fix task and sends the feature back to 7. `verify_rounds` (3) guards the loop.

**My pick:** yes.

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · One `tests.yaml` for requirement tests and task tests, or two files?

**Context:** A test record says what it covers: `covers: [REQ-028-003/AC-1]` is a requirement test, `covers: [T09]` is a task test. Both levels exist in the plan.

| Choice | Gives | Costs |
|:--|:--|:--|
| A — one `tests.yaml` | One coverage check, one approval, one place to read | The two levels sit in one list |
| B — `tests.yaml` + `task-tests.yaml` | The levels apart on disk | Two checks, two approvals, two files to keep in step |

**My pick:** A. `spex show <dir> --tests` prints them grouped by level.

**More:** ⚪ DETAIL → 2

────────────────────────────────────────

### 3 · Script by default, session only with a reason?

**Context:** A UI scenario can be proved two ways. A `script` is Playwright code that the spex script runs: red before the code, green after, the same in CI. The tester uses the Playwright MCP to explore the running app and get the selectors. A `session` is a tester agent that follows the steps in the browser and writes evidence with screenshots. A session is an agent's claim with artifacts; a script is the script's proof.

- A — script by default; `kind: session` needs a `why` (a visual judgment, a live run that spends real resources, a third-party UI with no API)
- B — session by default for every UI scenario; scripts for APIs and CLIs

**My pick:** A. A session is one agent run with a browser on every verify round.

**More:** ⚪ DETAIL → 3

────────────────────────────────────────

### 4 · In auto mode, can the decider change a record on a `spec` verdict?

**Context:** When a test fails and the decider finds the record wrong (a contradiction with another record, an impossible value), the fix is a record change, not a code change. Today only `review` can do that, through a spec-gap question.

- A — yes: a question in `requirements.yaml`, answered `by: agent` with evidence, the record changes, its tests are re-planned, a fix task follows if the code must change; once per record per feature, the second time a person
- B — no: a `spec` verdict always stops for a person

**My pick:** A. It is the same rule as auto everywhere else, and the verify report and the archive list every record the agent changed.

────────────────────────────────────────

### 5 · Build `spex go` after this, as its own spec?

**Context:** `spex go <dir>` would run each stage in a fresh `claude -p`, print each stage's report, send a macOS notification, and stop only at `(a person)`. That is what "notified about results, no clicking" needs. It is separate from the testing process.

**My pick:** yes, after the testing process lands.

**More:** ⚪ DETAIL → 5

────────────────────────────────────────

Reply `ok` to take all my picks, or answer by number.

---

## 🟡 WARNINGS

- A test with `touches:` writes real systems (a merge on a playground) on every verify round. The one-time list `live:` in `.spex/config.yaml` is your yes. A test that touches a system outside the list fails `spex check`, so no run asks you again.
- `tests.yaml` is a format bump (1 → 2). `spex update` builds it from the test names in `acceptance_dir` for a repo that has tests already. nex 028 is the first migration; its `T10` becomes a session test and stops being a task.

---

## ⚪ DETAIL

### For 1 · who does what

| Stage | Who | Writes | The proof |
|:--|:--|:--|:--|
| `tests` | the skill plans; `tester` agents write | `tests.yaml`, test files | `spex run --expect fail`: every script red |
| `implement` | `implementer` per task | code inside `paths` | `spex done`: the task's scripts green now |
| `verify` | the skill; the script; `tester` per session; `decider` per failure | evidence, fix tasks, test rewrites, questions | every test green, evidence in `.spex/evidence/` |
| `review` | `reviewer` per task | fix tasks, deferred list | the diff and the evidence |

The truth and the proof are separate on purpose. `requirements.yaml` and `tasks.yaml` are the truth. `tests.yaml` and the test files are the proof. The decider judges the proof against the truth, and changes the truth only on a `spec` verdict (question 4).

The gate for one task changes with this. Today `gate implement T09` wants a requirement test red, and T09 had none of its own, so it borrowed T01's and the gate could not work. With `tests.yaml`, the gate wants the task's own tests red: every `script` whose `covers` names the task or one of the task's scenarios. A setup task gets a task test (`make validate-k8s` exits 0) and never borrows.

The loop at `verify`, one failure at a time:

1. One `decider` gets: the test record, the record or task it covers, the evidence (output, observed values, screenshots), the code under `paths`. Verdict: `test`, `code` or `spec`.
2. `test`: a `tester` rewrites the script, or the steps of the session, from the record. The test runs again.
3. `code`: append a task with `kind: fix`, `source: TS07`, the paths. `NEXT /spex:implement`. Its gate is natural: TS07 is red.
4. `spec`: question 4.
5. Past `verify_rounds`, or a second `spec` verdict on one record: `(a person)`, with both verdicts in the reason.

A `session` never closes a task, because the script cannot check an agent's claim. Tasks close on scripts. Sessions run at `verify` only, when the whole app is up.

What changes in spex, as a list:

- `schemas/tests.schema.json` and `src/rules/tests.ts`: `TEST-COVER` (every scenario and every task has a test), `TEST-NAME` (a script's name carries the ids and is found in its file), `TEST-PERSON` (no step names a person as the actor), `TEST-TOUCHES` (every touched system is in the config's `live:`), `TEST-SESSION-WHY`.
- `TASK-PERSON` on `tasks.yaml`, the same rule for `instructions` and `done_when`.
- `.spex/config.yaml`: `drivers:` (driver → command, `{ids}` inside), `live:` (the systems a test can write), `verify_rounds`.
- `spex run`: runs by test id or by task; `RUN-SKIPPED` keeps its rule, and its fix text no longer says "keep the live run in `done_when`".
- `spex verify <dir>`: the script part of stage 8: every script, the evidence, the list of sessions to perform.
- `skills/verify/SKILL.md`: new. `skills/tests/SKILL.md`: plan first, then testers. `skills/implement/SKILL.md`: the "go-ahead nobody gave" block goes away; the gate uses the task's own tests.
- `agents/tester.md`: three briefs. `write <dir> TS01 TS02…` (a batch of scripts, red), `perform <dir> TS07` (one session, evidence with observed values and screenshots), `fix <dir> TS03: <claim>` (as today). It never reads the source folders.
- `.mcp.json` in the plugin: `@playwright/mcp`. The agents inherit it. Forge APIs are not bundled: a test calls them with the tokens in `needs`.
- `spex next` prints `auto: on` or `auto: off`. With this design `auto` covers `new`, `clarify`, the `spec` verdict at `verify`, and the spec-gap at `review`. No other place asks.

### For 2 · the shape of `tests.yaml`

```yaml
feature: "028"
tests:
  - id: TS01
    covers: [ REQ-028-003/AC-1, REQ-028-003/AC-2 ]
    kind: script
    driver: pytest
    file: platform/tests/acceptance/test_028_environments.py
    steps:
      - start the console with NEX_ENVIRONMENTS_FILE naming one environment, dev
      - GET /environments as operator "lukas"
    expect:
      - "200, one card dev with its last cut"
  - id: TS07
    covers: [ REQ-028-009/AC-1 ]
    kind: session
    why: a real press on the laptop cluster, one real merge on both playgrounds
    driver: browser
    steps:
      - merge the setup MR on both playgrounds through the API (agent-gh.py, agent-gitlab.py)
      - sign in at http://localhost:43000 with agent-sign-in.py
      - open /environments, press "Cut" on dev
      - wait for the run record (kind promote) to end, at most 120 s
      - read dev's head on both playgrounds through the API
    expect:
      - both dev heads contain develop's head
      - ended minus started is 120 s or less
    needs: [ GITHUB_TOKEN, GITLAB_TOKEN, "kubectl get nodes" ]
    touches: [ github:lukaskellerstein/nex-playground, gitlab:nex/playground ]
  - id: TS09
    covers: [ T09 ]
    kind: script
    driver: shell
    steps: [ make validate-k8s ]
    expect: [ exit 0 ]
```

The scenario in `requirements.yaml` is the claim: given, when, then, with real values. The test record is the procedure: what runs, with what, and what we observe. The step "merge the setup MR through the API" is the line that was "which Lukas merges" in nex. `needs` is the only `(a person)` left: a token or a cluster, given once. The script checks `needs` at the gate and names the missing one.

### For 3 · script or session

A tester that writes a Playwright script needs the selectors. Before the code exists it writes them from the contract and the spec (`/environments`, a button "Cut"). When the app runs, it opens it with the Playwright MCP, reads the page, and fixes the selectors. That is reading the interface, not the source, so the rule "never reads source" holds. A session test is the right tool where a script cannot judge: a layout, a chart, a one-off live run that spends real money or real merges and a person wants watched. Both kinds remove every manual step.

### For 5 · `spex go`

A loop in the script: `spex next --json`; if the step is a skill, start `claude -p "<command>"` with a fresh context; print its 15-line report; `osascript` a notification with the `STATUS:` line; repeat. It stops at `(a person)` and at `(wait)`. Context stays small because every stage is a new process, which is what the `/clear` in the NEXT block already asks for by hand. It needs its own spec: the permission mode for the headless runs, where the reports go, and how a running loop is stopped.

> Shape: OPTIONS. Why: five decisions, you must pick.
===== 2026-11-07T13:21
I agree with the wall: the one who writes a claim must not write its proof. I disagree in three places, and they change the design. One, the acceptance scenario is the claim, not the proof, so it stays with the analyst; what moves out is the "how" (`verification`, `verify`). Two, test code must exist before the code, not in parallel: red first is the only mechanical proof that a test is real. Three, "the spec is done" is the script's verdict, not the reviewer's, and the process ends with a merge, so `archive` is folded into a `ship` stage, not dropped.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this process, v2?

**Context:** Seven phases, four files of truth and proof, seven agents. The analyst is the skill in your chat, not an agent, because it talks to you (or to the decider in auto). Everyone else is a subagent.

1. **analyze** — analyst → `spec.md`, then `requirements.yaml`: EARS records with scenarios. Then a test analyst agent → `tests.yaml`, one test per scenario; a record it cannot write a test for goes back as a question. You approve both.
2. **plan** — analyst → `tasks.yaml` (`done_when`, no `verify`). Test analyst → task tests appended to `tests.yaml`. You approve both.
3. **test-develop** — test developer agents → the test code, every script red.
4. **develop** — developer agents, one per task; the gate is the task's own tests red, `spex done` is its scripts green.
5. **verify** — the script runs every script over the whole feature; tester agents perform every session; a decider judges each failure: test, code or spec; the owner fixes; back to 4 if code.
6. **review** — reviewer agents read the diff and the evidence; quality and unrequested changes only.
7. **ship** — the branch is merged through the forge API, the feature is `built`, the lessons go to the next planned step. This is today's `archive` plus the merge.

Dropped: `quick`, `sync`. Renamed: `implementer` → `developer`.

**My pick:** yes.

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · Does the scenario stay with the analyst?

**Context:** Today a record has `acceptance` (given, when, then, real values) and `verification` (`mode`, `method`). You saw no test section because `acceptance` is the claim and `verification` is the only "how" in there.

- A — the scenario stays in the record, written by the analyst. `verification` moves to `tests.yaml`. The test analyst can add tests a scenario does not cover, with `covers: [REQ-028-003]`, and report a record it cannot test
- B — the record keeps only the EARS sentence. The test analyst writes the scenarios too

**My pick:** A. A requirement without its example is not a requirement: "the app has a web UI" means nothing until someone writes "GET /environments returns one card dev". If the test analyst writes that, the test analyst decides what the requirement means, and the wrong role owns the claim. The same holds for `done_when` on a task.

**More:** ⚪ DETAIL → 2

────────────────────────────────────────

### 3 · Test code before the code, or in parallel?

**Context:** You described a developer and a test developer who work independently, and a first run at verify. Independence is right. The order is the question.

| Choice | Gives | Costs |
|:--|:--|:--|
| A — tests first, red, then the code | Proof the test is real; the developer has a target; the T05 bug is caught before any code | Phases 3 and 4 run one after the other |
| B — in parallel, first run at verify | Wall-clock time | A test that passes without the feature is found late or never; proof needs a mutation per test |

**My pick:** A. Independence comes from the walls, not from the clock: the developer cannot edit a test, the test developer cannot read the source.

────────────────────────────────────────

### 4 · Two agents for tests, or one with three briefs?

**Context:** Three jobs touch tests after the plan: write the code, rewrite one wrong test, perform a session in the browser. Write and rewrite are the same work: a test from its record, proved red or by a mutation.

- A — `test-developer` writes and rewrites test code; `tester` performs sessions and writes evidence. One brief each
- B — one `tester` with three briefs, as I proposed last time

**My pick:** A. A session agent carries page snapshots and screenshots; a test developer carries the harness conventions. Two small contexts beat one wide one.

────────────────────────────────────────

### 5 · Fold `archive` into `ship`, instead of dropping it?

**Context:** `archive` marks a feature `built` after the merge, retires superseded records, and routes its lessons into the next planned step. nex has 28 planned steps (029 to 056), and a planned step opens only when its dependencies are `built`. You also want the merge done by the process through the GitLab API, not by you.

**My pick:** yes. `ship` = merge through the API, then what `archive` does today. One stage, no click.

────────────────────────────────────────

Reply `ok` to take all my picks, or answer by number.

---

## 🟡 WARNINGS

- Without `quick`, a one-line change walks through seven phases and about ten agent runs. If that hurts, the fix is a `size: xs` in `spec.md` that lets `tasks` emit one task and the test analyst one test, not a second skill.
- The reviewer must not re-check what the script proved. "All tasks done, all tests green, no task forgotten" is `spex gate review` and `spex coverage`. An agent that re-reads it costs tokens and is less reliable than the script. The reviewer reads the diff for what no test can see.

---

## ⚪ DETAIL

### For 1 · who writes what, and the walls

| Role | Where | Writes | Never |
|:--|:--|:--|:--|
| analyst | the skill, your chat | `spec.md`, `requirements.yaml`, `tasks.yaml` | a test, a line of code |
| test analyst | agent | `tests.yaml` | a record, a task, code |
| test developer | agent | test code | reads `source_dirs`; edits a record |
| developer | agent | code inside `paths` | a test; a protected path |
| tester | agent | session evidence | code, tests, records |
| decider | agent | nothing | writes anything |
| reviewer | agent | findings | code, tests |
| researcher | agent | nothing | writes anything |

The developer reads the tests: they are its outer loop. The wall is "cannot edit", not "cannot see". Coding to a test that was written from the record is implementing the record.

Truth and proof, by file:

| File | Holds | Owner |
|:--|:--|:--|
| `requirements.yaml` | the claim: EARS sentence, scenarios, interfaces, questions | analyst |
| `tasks.yaml` | the build: approach, design, tasks with `done_when` | analyst |
| `tests.yaml` | the proof plan: per scenario and per task, kind, driver, steps, expect, needs, touches | test analyst |
| test files | the proof | test developer |
| `.spex/evidence/` | what ran, when, on which tree | the script, and the tester for sessions |

`verification` leaves the record. `verify` and the borrowed-requirement hack leave the task: `requirements` becomes optional on a setup task, and the coverage rule is "every task is covered by at least one test, through its scenarios or its own". That is why `verify` was on only some tasks: it was "extras only", and the rest was implicit. Now every task's proof is explicit and in one place.

The loop at verify, per failure: the decider gets the test record, the claim it covers, the evidence and the code under `paths`, and returns `test`, `code` or `spec`. It never fixes. `test` → test developer rewrites, rerun. `code` → a `kind: fix` task, `NEXT /spex:develop`, its gate is red by nature. `spec` → a question in `requirements.yaml`, the analyst skill settles it (decider in auto, you otherwise), the record changes, the test analyst re-plans its tests. Guards: `verify_rounds`, and one `spec` change per record per feature.

Why the test analyst runs twice: after requirements it is a testability review before any planning. A record with no possible procedure is vague, and that is cheaper to find before `tasks.yaml` exists. After tasks it adds task tests, which need the task's names.

### For 2 · claim and proof, on both levels

| Level | The claim (analyst) | The proof plan (test analyst) |
|:--|:--|:--|
| requirement | `REQ-028-003/AC-1`: given one env dev, when GET /environments, then one card dev | `TS01`: pytest, start the console with the env file, GET as operator, expect 200 and the card |
| task | `T09 done_when`: `make validate-k8s` passes and both shipped files pass their checks | `TS09`: shell, `make validate-k8s`, expect exit 0 |

The claim says what is true. The proof plan says what runs, with what, and what we observe. Two roles, two files, and the decider has both sides when a test fails.

> Shape: OPTIONS. Why: five decisions, you must pick.