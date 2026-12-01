# spex — a project decision log: later specs follow a decision until a spec replaces it

> **Status:** v1.1 · 2026-12-01 · a brief for spex, not built yet. The build starts after the owner's ok on this version.
>
> **History:** v1.0 came from a Dex discussion. Dex 018 ("living docs") gave this job to spex on 2026-12-01: "the decisions that later specs must follow ... go to spex, not to Dex: a project decision log, where a later spec replaces a decision only with a new one that supersedes it" (`dex/docs/my-specs/018-living-docs/README.md`, the note "Changed scope"). v1.1 has the review of v1.0 (12 holes, each checked in the spex source) and the owner's answers of the same day.

## Why

A decision lives inside one spec today, in three places:

- the `Decisions` section of `spec.md`, as text (`D1 … (by agent, high)`, `D3 … (you, question 1)`);
- `design.decisions[]` of `tasks.yaml` (`D1`, `text`, `why`), written by the planner;
- `questions[]` and `unknowns[]` of `requirements.yaml`: the answers and the facts of the research.

A later spec sees a decision in two ways only:

- `spex show <dir> --inherited`. It reads only the specs in `depends_on`, and it prints only `unknowns[]` and `design.decisions[]` (`src/commands/show.ts:111`). An answer of the person in `questions[]` never reaches it.
- One line in its note from the close step `later` (`Files are in S3 now ← 003`). This works only if the note already existed when the deciding spec closed.

So a later spec can undo a decision without anyone seeing it. This happened in Dex:

- Spec 001 put the learnings in `.claude/rules/learnings.md`, because the SDK loads that file into every agent by itself (`specs/001-autonomous-ralph-loop/spec.md:136`, FR-018).
- Spec 004, "logs alignment", moved all project data to `.dex/` (`specs/004-logs-alignment/spec.md:73`, FR-005). It never names the auto-load. Since then, nothing reads the learnings back to an agent.

The other way round is a problem too. A spec cannot say "this decision of spec 3 no longer fits", and nothing records that a decision was replaced, or why. Dex runs many specs in a row with no person present, so a silent undo hurts most there.

**Measured on 2026-12-01** (Dex specs 001 to 016, in the spec-kit format, so a stand-in for a spex project): 174 decisions, 81 of them lasting (47%). 23 lasting decisions changed later: 18 said so, 4 were silent, 1 was a compatible change. One silent change undid a choice in the code (001 → 004 above). The other 3 silent changes were errors in the record, for example 009 picked Vitest on a false premise. After spec 016, 58 lasting decisions are still valid. As one line each they take 5,204 bytes, about 1.3k tokens. 45 of them bind some paths, 13 bind the whole project.

The README rejects a handover file that every spec reads (`plugins/spex/README.md:1827`, "Lessons are routed, not collected"). The decision log answers each of its four points:

| The objection | The answer |
|:--|:--|
| It grows without bound | only lasting decisions are in it; a replaced decision leaves the list; `DEC-LIST-SIZE` warns past `limits.decisions_bytes`. Dex after 16 specs: 5.2 KB |
| It is addressed to nobody | each entry names the spec that made it, who decided, and the paths it binds |
| Nobody prunes it | a spec that replaces a decision supersedes it, and the close marks the old one |
| Model text nobody reviewed becomes an instruction | only decisions of a closed spec count. In auto mode nobody read the plan, so the last reply of the close lists each new lasting decision and each supersede, with who made it |

## Decided by the owner, 2026-12-01

| # | Point | Decision |
|:--|:--|:--|
| 1 | Where the log is | No new file. Each decision stays in the spec that made it. The script computes the list, as `spex index` does for records. The readable view is `spex show --decisions --project` |
| 2 | Size of a supersede | The existing big/small rule. A decision of the person `(you)` is big. A decision of an agent is small. Two guards stay: a supersede always names the old id and gives a why (a check rule); a change against an accepted decision with no supersede is a review finding |
| 3 | What gets in | Only decisions marked lasting |
| 4 | A change against a decision, found in review | P1 |
| 5 | What a plan reads | Every accepted decision. Only review filters by paths |
| 6 | An existing project | Empty by default, plus a one-time seed from a list that a person checked |
| 7 | Where this brief lives | `docs/spex/` at the repo root, because everything in `plugins/spex/` ships with the plugin |

## What changes

### 1 — Where a lasting decision lives

The rule of records holds for decisions too: "Spec folders stay where they are" and "The current truth is computed" (`plugins/spex/README.md:1767-1771`). A record's status lives in its own file, and the close sets a superseded record to `retired` there (`src/commands/close.ts:49`). A decision works the same way.

**`requirements.yaml` gets `decisions[]`**, written by the analyst. It holds the lasting decisions of the spec only. The text of each one stays under `Decisions` in `spec.md`, with the same `D` number. `README.md:696` already names this field, but the schema does not have it yet.

| Field | Holds | Written by |
|:--|:--|:--|
| `id` | `D3`: the number of the line under `Decisions` in `spec.md` | analyst |
| `text` | the decision, one sentence | analyst |
| `why` | the reason; for a bug, what broke | analyst |
| `by` | `you` or `agent`. An answer that nobody gave (`by: default`) counts as `agent` | analyst |
| `paths` | path globs the decision binds; `**` binds the whole project | analyst |
| `supersedes` | the log id it replaces, optional | analyst |
| `status` | absent while accepted; `superseded` | the script, at the close |
| `superseded_by` | the log id that replaced it | the script, at the close |

**`design.decisions[]` of `tasks.yaml` gets three optional fields:** `lasting: true`, `paths` and `supersedes`. The planner's decisions are lasting too. In spex-ecommerce 001, `tasks.yaml` D1 says "no build step, no new npm package". Spec 004 (online payment) will need a package for payments. A planner's decision is always `by: agent`.

**The log id names the file**, because both files count from `D1`. In spex-ecommerce 001, D1 of `spec.md` is "the seed has no sizes" and D1 of `tasks.yaml` is "no build step". So:

- `DEC-001-S1`: D1 of `spec.md` (and `requirements.yaml`) of spec 001;
- `DEC-001-T1`: D1 of `tasks.yaml` of spec 001;
- `DEC-001-2`: a seeded entry, with no letter (section 5). It never collides with the other two.

A decision is **accepted** when its spec is closed, that is when the commit of the close step `built` is on the base branch. Until then it belongs to the open spec only.

### 2 — In: the plan marks it, the close accepts it

- The analyst writes an entry in `decisions[]` when a decision binds beyond this spec. Examples from spex-ecommerce 001: the stack (Node.js and SQLite, no build step), the data file `data/kettlebird.db`, prices in CZK, the port 3000.
- The planner sets `lasting: true`, with `paths`, on a design decision that binds later specs.
- `spex check` warns with `DEC-NO-WHY` for a lasting decision with no `why`.
- Nothing is copied at the close. The closed spec is the record.

### 3 — Out: supersede, never edit

- A spec that must change an accepted decision writes its own decision with `supersedes: DEC-003-S2` and its `why`.
- **Guard 1, a check rule.** `DEC-SUPERSEDE-WHY` (error): a decision with `supersedes` and no `why`. `DEC-UNKNOWN` (error): `supersedes` names an id that is not an accepted decision, because it does not exist or is superseded already. `spex end plan` refuses while either error is there.
- **The size follows the existing rule** (`plugins/spex/README.md:391-398`):
  - The old decision is `by: you`: it is big, through the first row of that table ("Something you said"). In `plan`, the analyst's draft returns it under `supersedes:`. `shape.md` sends it to `clarify.md` as a question, with the old decision word for word under Context. In `implement`, the decider sizes it as big, as it does today. In auto mode the decider answers, and the digest lists the answer.
  - The old decision is `by: agent`: it is small. It stays like an assumption. The plan digest lists it under `Replaced:`, one line each: old id → new id, and the why.
  - No fourth row joins the table. Example: spec 009 of spex-ecommerce adds sizes, so it supersedes DEC-001-S1 ("the seed has no sizes", by agent). This does not stop the run, because the person's own idea asks for sizes.
- **At the close**, step `built` sets the old entry to `status: superseded` with `superseded_by`, in the file that holds it: `requirements.yaml` or `tasks.yaml` of the old spec, or the seed file. This is the same write that sets a superseded record to `retired` today. The text stays in the file and in git.
- **Guard 2, review.** The reviewer reports a change against an accepted decision with no `supersedes` as **P1**. The reviewer already gives P1 to a broken boundary (`plugins/spex/agents/reviewer.md`).

### 4 — Read: what is accepted, and nothing else

- **`spex show <dir> --decisions --project`** prints every accepted decision of the closed specs and of the seed, one line each. It never prints a superseded entry. This is the readable view:

  ```
  DEC-001-S2  The store is one Node.js app in TypeScript with no build step, data in one SQLite file  (001, agent)  # **
  DEC-001-S13  Every price of the store is in Czech koruna, CZK  (001, you)  # src/**
  ```

- **`spex show <dir> DEC-001-S13`** prints one entry in full: the why, who, the paths, the status, and what it superseded or what superseded it. This works like `spex show <dir> <REQ-id>` today.
- **In `plan`**, every agent that reads `--inherited` today also reads `--project`: the analyst in `fit.md`, `shape.md` and `records.md`, and the planner in `tasks.md`. The list is not filtered, because the spec has no paths before `tasks.yaml` exists. Dex 004 wrote its undo into the spec text, before any task. Cost: about 5 agent runs × 1.3k tokens per plan.
- **In `implement`**, a task's `design` field also takes a log id (`DEC-001-S13`). The pattern now is only `^[MED][0-9]+$` (`schemas/tasks.schema.json:263`). `spex show <dir> <task>` prints the text and the why of each log id that the task names.
- **In `review`**, the reviewer reads only what the script prints ("Do not explore"). So `spex show <dir> --review --task <T>` adds each accepted decision whose `paths` match a file of the task's diff. `**` always matches.
- **`DEC-LIST-SIZE`** (warning): the `--project` list is larger than `limits.decisions_bytes`, 8000 by default.

### 5 — An existing project: a one-time seed

- A project starts with an empty list.
- **`spex seed-decisions <file>`** reads a list that a person checked. It writes `specs/decisions-seed.yaml`, one entry per line, and commits it on the base branch, as `spex commit` does with the notes. If that file exists, the command refuses (`SEED-EXISTS`), because a seed happens once.
- The format of the list is the format of the readable view, so a person checks the same lines they will see later:

  ```
  DEC-002-1  Write .dex JSON files atomically: write .tmp, then rename  (002)  # **
  DEC-011-8  No source file over 600 lines — because npm run check:size enforces an allow-list  (011, you)  # **
  ```

  `— because …` is optional. `you` after the spec number marks a decision of the person. Without it, the entry is `by: agent`.
- The seed file is the home of these entries. They have no spex spec folder: Dex specs 001 to 016 are spec-kit folders, with no `requirements.yaml`. The close sets a seeded entry to `superseded` in this file. `featureDirs` (`src/specs.ts:13`) reads folders only, so the file in `specs/` is never taken for a spec.
- `DEC-NO-WHY` does not apply to a seeded entry. A person checked the list.
- **For Dex**, the list is Appendix A. Seed it after 017 is closed and before 018 starts its plan.

### 6 — How it fits what spex has

| Today | After |
|:--|:--|
| `--inherited` prints goals, interfaces, decisions, entities and signatures of `depends_on` | It keeps everything except decisions. A lasting decision comes from `--project`, and a decision that is not lasting does not bind another spec |
| `later` gives each later note one line for each thing a spec learned, the Decisions included | It keeps wrong facts and changes to the list of specs. A lasting decision needs no `later` line, because every plan reads `--project` |
| A record `supersedes` a record. The close sets the old one to `retired` in its own file. `spex index` computes the live records | A decision `supersedes` a decision. The close sets the old one to `superseded` in its own file. `--project` computes the accepted ones |
| The last reply of the close lists the answers an agent gave | It also lists each new lasting decision and each supersede, with who made it |
| `README.md:696` names a `decisions` field that does not exist | The field exists, and the line says that it holds the lasting decisions |

## Changes from v1.0

| v1.0 | v1.1 | Why |
|:--|:--|:--|
| A new file `specs/decisions.yaml`, filled by a copy at the close | No new file. The list is computed | Owner, point 1. Records work this way already |
| A fourth row in the table of big changes: "always big" | The existing rule: `(you)` is big, `agent` is small | Owner, point 2. "Always big" stops spec 009 for sizes the person asked for |
| `lasting: true` "in `decisions` of `requirements.yaml`" | `decisions[]` is a new field, lasting decisions only | That field did not exist |
| `DEC-003-2` | `DEC-003-S2`, `DEC-003-T2`, and `DEC-003-2` for a seed | Two files count from D1 |
| `scope` for path globs | `paths` | `scope` already means a capability for records (`README.md:832`) |
| The plan reads the decisions that touch the spec's paths | The plan reads all of them. Only review filters | The spec has no paths before `tasks.yaml` |
| "The reviewer reads it" | The script adds the matching decisions to the review slice | The reviewer reads only what the script prints |
| "A developer gets the decisions its task names, as today" | A task's `design` takes a log id | The schema allows only `M`, `E`, `D` |
| "The hook refuses it, as it refuses `status.yaml`" | Removed | spex has no hook. With no new file, there is nothing to guard |
| `DEC-SUPERSEDE-DUP` | Removed | One spec is open at a time (`GATE-OPEN`), so two branches cannot both supersede |
| `DEC-NO-WHY` only | Also `DEC-SUPERSEDE-WHY` (error) and `DEC-UNKNOWN` (error) | Owner, point 2: guard 1 |
| An existing project starts empty | Empty, plus a one-time seed | Owner, point 6 |
| The S3 example | The measured Dex case, 001 → 004 | A real case |

## Picks made in v1.1

These choices are mine, made while I wrote v1.1. Name any one of them to change it.

- The field names `decisions[]`, `paths`, `supersedes`, `superseded_by`, and `**` for the whole project.
- The id letters `S` and `T`.
- The command name `spex seed-decisions`, the file `specs/decisions-seed.yaml`, and the line format.
- `limits.decisions_bytes` is 8000 by default. Dex measured 5,204 after 16 specs.
- `--inherited` stops printing decisions.

## Implementation order

0. **Measure.** Done on 2026-12-01 (see Why).
1. The schema and the types: `decisions[]` in `requirements.yaml`; `lasting`, `paths` and `supersedes` in `design.decisions[]`; the pattern of a task's `design`; `limits.decisions_bytes` in the config.
2. The computed list: `spex show --decisions --project`, `spex show <dir> <DEC-id>`, and the check rules `DEC-NO-WHY`, `DEC-SUPERSEDE-WHY`, `DEC-UNKNOWN`, `DEC-LIST-SIZE`.
3. The close: step `built` sets the old entry to `superseded`. The last reply lists the new lasting decisions and the supersedes.
4. The readers: the analyst (`fit.md`, `shape.md`, `records.md`), the planner (`tasks.md`), the plan digest (`Replaced:`), the review slice, and `spex show <dir> <task>`. Also `--inherited` and `later`.
5. The seed: `spex seed-decisions`.
6. `plugins/spex/README.md`: the files, the `show` commands, the table of check rules, the close, and line 696.
7. The tests, one flow with a remote included (the lesson of 3.0: a git flow gets a test with a remote, not only a local one).

## Verification (DoD)

- [ ] A spec with one lasting decision closes, and `spex show --decisions --project` prints it.
- [ ] The plan of the next spec runs that command in `fit.md`, `shape.md`, `records.md` and `tasks.md`.
- [ ] `supersedes` with no `why` gives `DEC-SUPERSEDE-WHY`. An unknown or superseded id gives `DEC-UNKNOWN`. `spex end plan` refuses in both cases.
- [ ] A supersede of a `(you)` decision is a question in `plan`. A supersede of an `agent` decision does not stop, and the digest lists it under `Replaced:`. In auto mode the decider answers the question, and the digest lists the answer.
- [ ] After that spec closes, the old entry is `superseded` with `superseded_by` in its own file. `--project` no longer prints it. `spex show <dir> <DEC-id>` still shows it.
- [ ] `spex show --review --task` prints the decisions whose `paths` match the diff, and every `**` decision.
- [ ] A task that names a log id in `design` gets its text and why from `spex show <dir> <task>`.
- [ ] `spex seed-decisions` writes `specs/decisions-seed.yaml` once and refuses the second time. The close sets a seeded entry to `superseded`.
- [ ] The last reply of the close lists the new lasting decisions and the supersedes.
- [ ] spex's own tests pass (`npm run check`).
- [ ] Dex: the seed from Appendix A after a person checked it, then the plan of 018 prints the seeded entries.

## Out of scope

- Lessons that are not decisions, for example a command that works, or a gotcha of a tool. They go to the project's `CLAUDE.md` or docs.
- A docs file of the log. The readable view is `spex show --decisions --project`. Docs kept in sync are open point 21 of the spex design, for later.
- An import from closed spex specs. Their decisions have no `lasting` mark, and the seed covers an old project.
- The process map in `plugins/spex/README.html`. The new reads and the flip happen inside boxes that exist already.

## Appendix A — the Dex seed list, not checked yet

An agent wrote these lines on 2026-12-01 from Dex specs 001 to 016. They are the 58 decisions that were still valid after 016. "Lasting" is the agent's call. The globs come from file names in the spec text, and nobody checked them against the tree. A person checks every line before the seed: drop the dead ones, mark the person's own decisions `you`, and fix the globs.

The owner named three that are dead after 017: DEC-015-5, DEC-016-3, DEC-016-14. They are listed apart, below the 55.

```
DEC-001-2  Stages call spec-kit through slash-command prompts, not its scripts directly  (001)  # src/core/*prompts.ts
DEC-001-3  One fresh query() per stage; no in-memory state crosses stage boundaries  (001)  # **
DEC-002-1  Write .dex JSON files atomically: write .tmp, then rename  (002)  # **
DEC-002-2  One writer per project via .dex/state.lock (PID, timestamp, 10-min staleness)  (002)  # src/core/state.ts
DEC-002-6  state.json carries a version; unknown versions read as absent  (002)  # src/core/state.ts
DEC-003-1  Agent results reach Dex as SDK structured output (outputFormat JSON schema)  (003)  # src/core/agent/**, src/core/schemas.ts
DEC-004-1  Dex home is ~/.dex/{logs,dev-logs}; paths.ts owns every global path  (004)  # **
DEC-004-2  Per-project Dex data lives only under <project>/.dex/, never .claude/  (004)  # **
DEC-005-1  Developer shell scripts live in top-level scripts/  (005)  # scripts/**
DEC-005-5  Destructive example scripts hard-code the dex-ecommerce path; no path argument  (005)  # scripts/*example*
DEC-007-1  Agent steps go to ~/.dex/logs/<project>/<runId>/phase-<N>_<slug>/steps.jsonl  (007)  # src/core/runs.ts, src/core/agent/**
DEC-007-3  JSON records use camelCase field names  (007)  # **
DEC-007-5  Run audit record is <project>/.dex/runs/<runId>.json, phases inline  (007)  # src/core/runs.ts
DEC-007-6  history:* IPC handlers take an explicit projectDir; no hidden active project  (007)  # src/main/ipc/history.ts, src/renderer/services/**
DEC-008-3  .dex/state.json is a local, untracked runtime cache  (008)  # src/core/state.ts
DEC-008-7  A paused state records a typed pauseReason  (008)  # src/core/state.ts, src/core/types.ts
DEC-008-9  State stores no branch name; read the current branch from git  (008)  # src/core/state.ts
DEC-009-1  AgentRunner has two methods: one per-stage step, one task phase  (009)  # src/core/agent/**
DEC-009-2  Runners register by name; an unknown name throws listing registered ones  (009)  # src/core/agent/**
DEC-009-3  Runner selector is .dex/dex-config.json, gitignored, default claude  (009)  # src/core/dexConfig.ts
DEC-009-4  Each runner's own config is .dex/<agent>-config.json beside the selector  (009)  # src/core/agent/**
DEC-009-6  Mock stage descriptor keys: delay, writes, appends, structured_output  (009)  # src/core/agent/MockAgentRunner.ts, fixtures/**
DEC-009-12  Runner precedence: RunConfig.agent, then dex-config.json, then claude  (009)  # src/core/agent/**
DEC-011-1  Tests: node --test for src/core, vitest plus jsdom for the renderer  (011)  # **
DEC-011-2  run() stays the public orchestrator entry, a thin mode dispatcher  (011)  # src/core/orchestrator.ts, src/main/ipc/orchestrator.ts
DEC-011-6  Each renderer service throws its own error class with a typed code union  (011)  # src/renderer/services/**
DEC-011-7  Every new module opens with a What/Not/Deps JSDoc block  (011)  # **
DEC-011-8  No source file over 600 lines; npm run check:size enforces an allow-list  (011)  # **
DEC-011-9  Stage modules live in src/core/stages/ and take OrchestrationContext  (011)  # src/core/stages/**
DEC-015-1  Claude Agent SDK 0.3.x, claude_code preset prompt, env merged over process.env  (015)  # src/core/agent/**, package.json
DEC-015-2  Dex writes no tracked file during a run; entry status is derived  (015)  # **
DEC-015-4  Switch branch only right before a stage, and only on a clean tree  (015)  # src/core/stages/**, src/core/git.ts
DEC-015-6  Policy is tracked .dex/policy.json; the PreToolUse hook never returns allow  (015)  # src/core/policy.ts, src/core/agent/permissions.ts
DEC-015-7  One humanInput queue for questions, approvals, pauses; "(Recommended)" marks the default  (015)  # src/core/humanInput.ts, src/renderer/**
DEC-015-8  Verify fix phase header is "## Phase <N>: Verify fixes V<k>", numeric N  (015)  # src/core/parser.ts, src/core/*prompts.ts
DEC-015-9  Pause on implement runs without progress, verify-round limit, or a repeated stage  (015)  # src/core/stages/**
DEC-015-11  One pure prompt builder per stage; agents commit as the project's rules say  (015)  # src/core/*prompts.ts
DEC-015-12  Existing projects: prerequisites only check; preflight commands gate runs  (015)  # src/core/preflight.ts, src/core/stages/**
DEC-015-13  Frozen files: deny writes when tracked at HEAD, diff-check after each stage  (015)  # src/core/policy.ts, src/core/agent/permissions.ts, src/core/stages/**
DEC-015-15  Mock config keyed by entry id with "*" fallback; mock commits "mock(<stage>): <id>"  (015)  # src/core/agent/MockAgentRunner.ts, fixtures/**
DEC-015-16  queue.kind (new or existing) is the one switch for project-kind rules  (015)  # **
DEC-015-17  Renderer re-reads a run snapshot at stage boundaries, never rebuilds state from events  (015)  # src/renderer/**, src/main/ipc/**
DEC-015-20  Next stage comes only from project files; no reconcile, no AI gap analysis  (015)  # **
DEC-015-21  Dex makes no stage commits; no branch, push or PR in existing projects  (015)  # **
DEC-015-22  The feature list is tracked .dex/queue.json, one queue for both project kinds  (015)  # src/core/queue.ts
DEC-015-23  Headless dex run CLI shares the app loop; exit codes 0/1/2/3  (015)  # src/core/cli.ts, src/core/cli/**
DEC-016-1  Dex runs checks itself (sh -c, own process group), never through an agent  (016)  # src/core/sensors.ts, src/core/stages/**
DEC-016-2  Sensor result is pass/fail/timeout/error/flaky; red-first reads declared failExitCodes  (016)  # src/core/sensors.ts, src/core/gates.ts
DEC-016-5  Done record is .dex/evidence/<id>/done.json v2; a v1 verify.json reads as absent  (016)  # src/core/evidence.ts
DEC-016-8  Implement may only tick task checkboxes in tasks.md; any other edit pauses  (016)  # src/core/plan-diff.ts
DEC-016-9  Per-stage write scopes in decideToolUse; the frozen test set is protected  (016)  # src/core/scope.ts, src/core/policy.ts
DEC-016-10  Test changes go through a "Test amendment" question and amendments.json  (016)  # src/core/agent/permissions.ts, src/core/evidence.ts
DEC-016-13  The verifier returns no verdict; gates pass only on sensor results  (016)  # **
DEC-016-15  Review digest is .dex/digests/<id>.md in a self-ignoring folder  (016)  # src/core/digest.ts
DEC-016-17  Events sensor_run, gate_decided, digest_written; IPC handler project:get-digest  (016)  # src/core/events.ts, src/renderer/**
```

Dead after 017 (the owner, 2026-12-01). They do not go into the seed:

```
DEC-015-5  Point spec-kit at the spec folder through env vars, never .specify/feature.json  (015)  # src/core/agent/**, src/core/stages/**
DEC-016-3  Agent-written, tracked <specDir>/acceptance.json is the canonical acceptance-test record  (016)  # src/core/stages/tests-stage.ts, src/core/gates.ts
DEC-016-14  Attempt log .dex/evidence/<id>/progress.md; newest 8,000 chars go into the next prompt  (016)  # src/core/evidence.ts, src/core/*prompts.ts
```
