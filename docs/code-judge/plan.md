# code-judge: the plan

Written on 2026-12-01, and widened the same day after the owner's review: the judge now
scores a project from five angles (section 4). The plugin was built the same day, in one
pass, because the owner asked for all of it at once ("implement all the skills"). So the
three stop points of section 9 did not stop the build. The section below says what is
built and where the build differs from this plan. The rest of this file is the brief as it
was written before the build. The plugin has its line in `.claude-plugin/marketplace.json`
since 2026-12-01, by the owner's word.

## Build status (2026-12-01)

Built: the script (`src/` → `scripts/code-judge.mjs`), `rubric.yaml`, the three skills, the
six agents, 19 script tests on 6 fixtures (`npm run check` is green), the task file and the
two result files of section 10, and the 14 copies of section 8 with `selftest.yaml`.

Not done: the proof of section 8 has not run (checks 1 to 4), so the weights and the limits
are still a first guess. The owner has not confirmed any number of section 11.

The first real score (2026-12-01): the spec-kit result of section 10, in task mode, gets
**81.3** (Works 85.7, Code 70, Tests 90; Docs 87.5 and Ship 0 show and do not count). The
scorecard and its text evidence are in `docs/code-judge/scorecards/speckit-1.2.5-run1/`. The
script changed while this score ran, so score the result again before you compare with it.

What one score cost: 10 agents (3 judges, 1 reviewer, 1 docs judge, 1 breaker, 3 testers,
1 reproducer), 1.29 million tokens written, 21.4 million read from the cache, 0.43 million
out. With the prices of `docs/spex/lean/tools/cost.py` (fitted for Opus 5.5) that is about
**20 USD**, and about 40 minutes. The guess of section 9 was 4 to 8 USD. The three testers
are 7.5 USD of it, the reviewer 3.6 and the docs judge 3.3. The session ran on another
model, so the real number can differ. The spex result passes the five run checks, and no
agent has judged it yet.

The second real score (2026-12-01): `agent-flywheel-os` as it is on disk, in project mode,
gets **54.5** (Works 28.1, Code 72.8, Tests 80, Docs 50, Ship 70). The scorecard and its
text evidence are in `docs/code-judge/scorecards/agent-flywheel-os/`. It cost 14 agents (6
judges, 3 reviewers, 3 reproducers, 1 docs judge, 1 breaker), about **27 USD** at the same
prices, and about 26 minutes. The reviewers were 9 USD of it, the judges 7, the
reproducers 6.

What this score says about the rubric, for the owner to decide:

- **Defects is 0 for any project of real size.** Three reviewers wrote 23 findings, and 20
  different ones were shown (2 P1, 18 P2). Five shown P2 already give 0, so the line cannot
  tell 5 defects from 20. A project with more units has more reviewers, so it loses more.
- A count for each 1,000 lines does not repair it alone: each reviewer reports at most 8
  findings, so a very large unit then gets a high score for its size.
- Works is 35 of the weights, so Defects at 0 moves the total more than any other line.
- **Changed in 0.2.0 (2026-12-06, rubric 2), on the owner's word.** Round 6 of the spex
  benchmark gave 0 of 25 to all six results. In task mode the line is now
  `25 × (1 − penalty ÷ budget)`, with a budget of 4 for each item of the checklist, and a
  new agent, the merger, joins the shown findings that have one cause. Project mode keeps
  the budget of 25. Also in 0.2.0: one reviewer for each slice of about 3,000 lines of code
  (`works.review_slice_lines`), in place of one for each unit. Each reviewer still reports at
  most 8 findings, so with one reviewer for each unit a tree with more units showed more
  defects (round 6: 11 reviewers for spec-kit, 4 for spex-lean). A defect count of 0.1 does
  not compare with one of 0.2. And a fourth skill, `/code-judge:defects --out <run>`: it runs
  only the reviewers, the reproducers and the merger of a finished run again, and computes
  the scorecard again with every other result as it is. Measured on three round 6 scores,
  the browser testers are 80 to 86 % of the time of a score, and they are not part of it.

Where the build differs from this plan:

| Plan | Build | Why |
|:--|:--|:--|
| A branch `code-judge` | The files are untracked on the branch that was checked out | Another session worked in the same folder. Nothing is committed, so the branch matters only at commit time |
| `madge` finds import cycles | An own detector in `src/metrics.ts` (TypeScript and JavaScript; `import type` does not count) | One less tool to pin, and it reads `.ts` imports with no config |
| A neutral lint config, with no tool named for Node | Biome with one fixed rule list (`configs/biome/`), also the source of cognitive complexity | One pinned tool. It has no rule for a promise that nobody waits for |
| Tools through `npx` | Node tools install once into `~/.cache/code-judge/node-tools-<hash>/` | A score does not download them again |
| The copies F, D and S are branches | Patch files in `docs/code-judge/selftest/`, applied to a `git archive` of the base | No commit in a repo that the owner did not ask to change |
| The breaker writes each break as a patch | It writes the new text of one line. The script makes the patch, applies it, checks that it builds, runs the tests and puts the line back | A patch that an agent writes by hand often does not apply |
| The script counts the lines that still name a tool or an id (1 and 0 in the two results) | It replaces them: a tool name becomes `TOOL`, an id becomes `ID` | The count was wrong: 48 lines of the spec-kit result name the tool or an id |
| The size cap of Simple is one of the caps of a score | `compare` applies it | Only `compare` holds more than one result |
| A dependency outside the task caps Technologies | Only with `allowed_dependencies` in the task file | "TypeScript on Node" is no list a script can check |
| Valid has no check for a Dockerfile | A Dockerfile has one (it starts with `FROM`, and every instruction exists) | Without it copy S2 went up by 5 points, only because its chart made Valid apply |

Things the build found that the plan did not say:

- The two testers share one browser, so tester 2 starts after tester 1.
- `docs` starts the product again on the same port. So the skill stops the product first, and
  then runs `breaks` and `docs`.
- Ship · Safe finds a secret in a definition file with patterns of its own. `gitleaks` scans
  the whole tree for Works · Defects.
- A test of a project can ask git a question (is the data file ignored?). So the clean copy
  is a git repo with one commit, as a person gets it from a clone. That commit holds no
  history.
- The neutral typecheck resolves imports the way a bundler does (`module: preserve`). With
  the Node rule, test files that Playwright loads failed for imports with no file ending.
- The neutral lint has no rule against an empty block or an empty pattern. Neither is a
  mistake, and Playwright needs the empty pattern.
- The three points above came from the second result (spex 3.1.0): it failed three of the
  five run checks, and each time the judge was the cause. Now both results pass all five.
- A test command that is red on the code as it is still judges the breaks: a break is
  caught there when more tests fail than before, or the exit code changes. That needs a
  count of failed tests in the output. With no count, the other test commands judge.
- `pip-audit` and `govulncheck` give no level, so every known hole counts.
- `go run <tool>@<version>` and the container engine do not work in the sandbox. `runs`,
  `ship`, `breaks` and `docs` run outside it.
- With the `docker-container` build driver an image stays in the build cache. The Ship
  check builds with `--load`.
- An agent can close a YAML list on a line of its own, one step too far to the left. The
  reader of the script repairs that before it parses.

What the first real project showed (`agent-flywheel-os`, Python, 3 units, 2026-12-01). Each
point was a fault of the judge, and each is fixed:

- A name that points at a secret (`secretKeyRef`, `secret: <name>`) counted as a secret. Now
  only a literal value under a name that ends with a secret word counts.
- A fake key in a test file counted as one P1. A secret in a test file is test data: it does
  not count, and the scorecard says how many there are.
- A base image in a cluster registry made Builds 0. Such a file is "not tried", because the
  machine is the cause.
- Two failed tests of 228 turned the whole test command off for the breaks (see above).
- Two units with the same test command were taken for one.
- `python-multipart` counted as a dependency that no file uses. The rubric has a list now,
  `code.used_without_import`: servers, database drivers and plugins of a framework.
- A uv project had no audit. The script now writes the requirements from `uv.lock`.
- Folders of git worktrees (`.worktrees/`) counted as units.
- A line inside a Python docstring or a block comment was picked as a place for a break.
- The docs step ran every command that the docs name. A doc of this project can name a
  command that changes a cluster. The rubric has a list now, `docs.never_run`: a command
  for a cluster, a cloud, a registry or a remote repo is never run, and it is `n/a`.
- Three reviewers wrote 23 findings. That is too much for one reproducer. Now one
  reproducer runs for each reviewer with findings (`check-evidence` prints a `SHOW:` line).

Limits that this project showed and that are still there:

- The Python adapter knows no start command, so Start is `n/a` unless a result file gives one.
- A container that needs settings to start (an env name from a ConfigMap) gets half of Builds.
- The map names some units `unknown` (an Electron app, a package with FastAPI inside).

## Start here

1. Read this file to the end before you write anything.
2. Work on a new branch `code-judge`, from `main`, in the main folder of the repo. Never
   commit, push or merge in this repo unless the owner asks. This file and
   `docs/spex/lean/tools/` may not be committed yet. Then they are plain files in the
   main folder, and a new git worktree does not hold them.
3. Do the work steps of section 9 in order. Each has a "done when".
4. Stop at the three stop points (after step 4, after step 8 and after step 10) and
   report. The owner decides what comes next.
5. This file was `plugins/code-judge/PLAN.md` at first, because the owner asked for it
   there. A plugin folder ships to users. On 2026-12-01 the owner said yes to the line in
   `.claude-plugin/marketplace.json`, and this file moved here, to
   `docs/code-judge/plan.md`.

## 1. Why this plugin

The owner built `spex` (spec-driven development, `plugins/spex/`) because spec-kit used
many tokens. A measured run on 2026-12-01 showed the opposite on one small spec: spex
3.1 cost 31.12 USD and about 96 minutes, spec-kit 1.2.5 cost 15.88 USD and about 51
minutes. Cost and time are easy to count. **The outcome has no number.** Nobody can say
which tool produced the better code, so nobody can say which tool is worth its cost.

The owner's rule for that comparison: a tool may cost a little more or be a little slower
only when its outcome is far better. With the same outcome it must be cheaper and faster.
What counts is outcome for cost, compared between the tools.

The owner also wants the judge for its own sake: "it might be helpful to be able to judge
any code that we have". So this is an independent plugin. It knows nothing about spex.

On review the owner widened the judge: "This judge would judge the project from multiple
angles. The implementation angle is one of them but the others might be there as well."
The other angles the owner named are the tests, the documentation, the specifications
and the deployment. A project with no deployment: "It might just give it a score of zero
and it will be fine." And the limit: "I don't want to overcomplicate this code judge."

**The risk the owner named:** "It's crucial that this scoring mechanism would score the
implementation correctly. Otherwise we will optimize the specs against the wrong scoring."
So the judge is tested itself (section 8) before anyone trusts a score.

## 2. What it is

A Claude Code plugin, `code-judge`. It gives a project five scores from 0 to 100, one for
each angle, and one total. Behind every score are its lines, and the evidence for every
point it takes away.

| Command | What it does | What it leaves |
|:--|:--|:--|
| `/code-judge:score [path]` | Judges the project in a folder as it is. With `--base <ref>` the Code and Tests angles look only at what changed since that commit. With `--task <file>` it also checks that the product does what a task asked. With `--result <file>` it takes the start and test commands of one result from that file | a scorecard: `<out>/scorecard.json` and `<out>/scorecard.md`, with an `evidence/` folder |
| `/code-judge:compare <scorecard>…` | Puts scorecards of the same task side by side, with the cost and the minutes of each result. It says which result wins by the owner's rule (section 6, Compare) | one table and one verdict, in the reply and as `compare.md` |
| `/code-judge:selftest` | Runs the proof of section 8 | a report: each check with pass or fail |

Two modes follow from the arguments:

- **Project mode** (no `--task`): all five angles count. For any repo.
- **Task mode** (`--task`): for a benchmark, where several tools built the same task.
  Works also checks what the task asked. Docs and Ship count only when the task file
  asks for them.

Not in this plugin: fixing the code, reviewing a pull request line by line, and running
the tools that are compared. It judges a result. It does not produce one.

## 3. The values of the Code angle

In the owner's words, 2026-12-01. The code should:

- be clean;
- follow the SOLID principles;
- be easy to read;
- be as simple as possible while achieving the outcome that is expected;
- follow the technologies that are defined for the project, and the best practices for
  the development.

"It should not overcomplicate things."

These five are the five criteria of the Code angle. Do not rename them.

On review the owner asked if more belongs here: performance, readability, complexity,
time and space complexity, KISS and other known principles. The answer, which the owner
took:

- **No sixth judged value.** A judged value costs agents and adds noise. A judge cannot
  tell two values apart that overlap, and then the score is unstable. A known principle
  goes into one of the five, as a metric that can cap a level.
- **Performance and security are measured in the Works angle.** They are about what the
  product does, not about how the code reads.

| Known principle or measure | Lives in | Metric |
|:--|:--|:--|
| Readability | Easy to read | cognitive complexity, depth of nesting, length of a function |
| Complexity | Easy to read, Simple | `lizard`, the cognitive-complexity rule of the linter |
| KISS, YAGNI | Simple | dependencies that no file imports, size against the smallest result |
| DRY | Clean | copied code (`jscpd`) |
| SOLID, coupling, cohesion | SOLID | import cycles (`madge`) |
| Time and space complexity | Works · Defects | a slow path, timed at two data sizes |
| Performance | Works · Runs and Asked | measured times and memory, a limit from the task file |
| Security | Works · Defects | `npm audit`, `pip-audit`, `govulncheck`, `gitleaks` |

ISO/IEC 25010 is the standard list of quality characteristics. It was used one time, to
look for gaps: performance, security and portability (the Ship angle) were the gaps. It
is not the rubric.

## 4. The scorecard

The owner took the five angles on 2026-12-01. **The weights, the points of the lines and
the limits are a first guess of this plan. The owner has not confirmed them**, so keep
every weight and every limit in one file, `rubric.yaml`, and never in code.

| Angle | Weight | Question it answers | Counts |
|:--|:--|:--|:--|
| Works | 35 | Does the product do the job, run, and hold no real defect? | always |
| Code | 25 | Does the code hold the five values? | always |
| Tests | 15 | Do the project's tests notice when the code breaks? | always |
| Docs | 15 | Can a new person trust the docs and the history? | project mode; task mode only when the task file asks |
| Ship | 10 | Can the product run on another machine? | project mode; task mode only when the task file asks |

Every angle is a score from 0 to 100, from its lines:

| Angle | Line | Points | Measured by |
|:--|:--|:--|:--|
| Works | Asked | 60 | task mode only: testers walk a checklist |
| Works | Defects | 25 | agents find, a second agent proves; two scanners |
| Works | Runs | 15 | a script: install, start, build, lint, own tests |
| Code | Clean, SOLID, Easy to read, Simple, Technologies | 20 each | three judges; metrics can cap a level |
| Tests | Breaks caught | 100 | a script applies 10 breaks; a flaky test takes 20 away |
| Docs | Start, Truth, Architecture, History | 25 each | a script, then one judge |
| Ship | Present, Builds, Valid, Safe, CI | 20 each | a script |

Rules for the total:

- The total is the weighted mean of the angles that count.
- Project mode: all five angles count. Works has no Asked line there: Defects and Runs
  are out of 40, scaled to 100, and the scorecard says that Asked did not run.
- Task mode: Works, Code and Tests count. Docs and Ship are scored and shown, but they
  count only when the task file names them in `also_count`. A task that asked for no
  deployment must not pay a result for a Dockerfile that nobody asked for.
- An angle with nothing to judge is 0, not `n/a`: no test, no doc file, no deployment
  definition.
- A product that does not start gets 0 for Asked and Defects: nobody can check what does
  not run. The rule for a failed start is in section 6 (Runs).
- A check that cannot apply (a library has nothing to start), or a tool that cannot run,
  is marked `n/a`. Its points are spread over the checks of the same angle that do apply.
- More files, more tests, more documents or more infrastructure never add a point by
  themselves.

A score has no meaning without its versions. Every scorecard records the plugin version,
the `rubric.yaml` version, the model id of the judging session, the mode, and the commit
it judged. `compare` refuses scorecards with a different rubric version, a different
model or a different mode, unless `--force`.

## 5. Step 0 for every score: the map of the repo

A project can be one app, or an API with a UI, or several services. The judge never
guesses a structure. A script builds the map first:

1. Find the **units** by their manifest: `package.json`, `pyproject.toml`, `go.mod`,
   `Cargo.toml`, a `Dockerfile`, a compose file, a folder of Kubernetes manifests. A
   workspace root that only holds other units is not a unit.
2. Give each unit a **kind**: `api`, `ui`, `service`, `cli`, `library`, `infra`. Take it
   from what the unit declares (a framework in its dependencies, a `bin` entry, a `main`
   that listens on a port). When the signs disagree, the kind is `unknown`, and the
   scorecard says so.
3. Give each unit an **adapter**: the commands of its language for install, typecheck or
   build, lint, test, and the metric tools. Version 1 has adapters for the four languages
   the owner named: TypeScript and JavaScript (one adapter), Python, and Go. Any other
   language gets the generic adapter: size, complexity and copied code only, and a line
   on the scorecard that says what was skipped.
4. Write the **declared stack** of each unit: the language, the frameworks and the data
   store that its manifest names. In project mode this list is "the defined
   technologies" (section 6, Code).
5. With `--base <ref>`: mark for each unit which files changed.

How the angles use the map:

- Code and Tests run **for each unit**. A unit counts by its share of the code that is
  not a test (with `--base`: its share of the changed lines).
- Works, Docs and Ship run on **the whole product**.
- With more than one unit, Defects gets one more reviewer brief: the contracts between
  the units (does the UI call what the API offers, with the same field names and errors).

A result file (section 6, Asked) can name the units, the kinds, the start command and
the test commands. What the file says wins over what the script found.

## 6. How each angle is measured

The rule of the whole plugin: **a script measures everything a script can measure. An
agent judges only what needs judgment, with a fixed rubric, and must show its evidence.**

### Works · Runs (15 points, script only)

In a clean copy of the tree (a temp folder, no `node_modules`, no build output):

| Check | Points | Pass when |
|:--|:--|:--|
| Install | 3 | the install command exits 0 from the lockfile |
| Start | 3 | the product answers its health address within 60 seconds |
| Typecheck or build | 3 | exit 0 |
| Lint | 3 | 0 errors under the neutral config of the plugin (warnings do not count) |
| Own tests | 3 | every test command of the project exits 0, and at least one test ran |

A failed start can cost Asked and Defects too. So the script makes sure that the product
is the cause:

1. Before the start it checks that the port of the health address is free. A busy port
   stops the score with an error. No scorecard is written.
2. A start that fails runs one more time.
3. After two failures the script saves the output of the process as evidence. Only then
   does the product get 0 for Start, Asked and Defects.
4. When the machine is the cause (the call outside the sandbox was refused), the
   scorecard is marked `invalid`, and `compare` refuses it.

**Performance, recorded with no points:** the time to install, the time to start, the
response time of each entry point (median of 20 calls), the memory of the process after
those calls, the count of tests. No fair limit exists for an unknown project, so the
numbers only show. A task file can turn one of them into a limit: that is a checklist
item of kind `measure` (Asked), and the script decides it.

The neutral configs live in the plugin (`configs/`): one lint config and one strict
typecheck config for each adapter. The lint config holds only rules that find a mistake:
a variable that nobody reads, code that cannot run, a promise that nobody waits for. It
holds no style rule, because style is the job of the judge in the Code angle, and a
strict style config gives every project 0. The project's own lint and typecheck run too,
and the scorecard shows them, but only the neutral ones count. Else a project scores well
by having weak rules. The adapter brings its own pinned tools (`typescript`, the linter)
through `npx`. It never counts on the `devDependencies` of the project: the spex result
of section 10 has no typecheck and no lint of its own. For Go the neutral checks are the
tools of the language: `go build ./...`, `go vet ./...` and `go test ./...`.

The start and the test commands come from the result file. Without one, the script takes
the `start` script of the manifest, and reads the address from the first URL that the
process prints. It takes the `test` script, then every script with a name that starts
with `test:`. No address in 60 seconds: Start is `n/a`. The scorecard lists what ran.

A test command can start a browser, and a browser cannot start in the Claude Code
sandbox of this machine (section 10). So the skill runs `code-judge runs`,
`code-judge breaks` and `code-judge ship` with one Bash call outside the sandbox. When
that call is refused, the tests that need a browser are `skipped`, the first line of the
scorecard says so, and `compare` prints a warning next to that score.

### Works · Defects (25 points: agents find, a second agent proves)

1. One **reviewer** for each unit, on the blind copy, with one fixed prompt: report only
   real defects (a wrong result, lost data, a crash, a security hole, a slow path), each
   with file and line, when it happens, the effect, and P1 or P2.
2. One **reproducer**, a fresh agent, tries to show each finding: a command, a small test
   or a browser step that makes the wrong behavior visible. It saves that as evidence.
   A finding nobody can show does not count.
3. Points: `25 − 10 for each P1 − 5 for each P2`, never under 0. P1: likely in normal
   use, or data loss, or a security hole. P2: a wrong result in a rare but real case.

**Time and space complexity.** No tool reads them from a whole program. A slow path is a
loop inside a loop over the data, or one query for each row. The reproducer times it at
two data sizes, for example 100 and 10,000 rows. It is a P2 when the time or the memory
grows much faster than the data: 100 times the data, more than 1,000 times the cost.

**Security, two scanners.** Their output is the evidence, so no reproducer is needed:

| Scanner | Finds | Counts as |
|:--|:--|:--|
| `npm audit`, `pip-audit`, `govulncheck` (through the adapter) | a dependency that ships with a known hole of level high or critical | one P2 for all of them together |
| `gitleaks` | a secret in a file of the repo | one P1 |

### Works · Asked (60 points, task mode only)

Two YAML files, both kept outside the repo that the tools work in, so a tool cannot read
them. The **task file** is the same for every result of a task:

```yaml
task: kettlebird-001
idea: what the person asked for, in a few lines, with the answers they gave
technologies: [TypeScript on Node, SQLite, one process]
also_count: []                           # optional: docs, ship
checklist:
  - id: K1
    text: The teas show in groups by kind — green, black, oolong, herbal
    how: browser                         # browser | http | shell | file | measure
```

The **result file** says where one result is and how it runs. Two tools start their
products in two ways, so this cannot be in the task file:

```yaml
result: speckit-1.2.5-run1               # a label for compare; no agent ever sees it
tool: speckit-1.2.5                      # compare groups the runs of one tool by this
tree: {repo: ~/Projects/Github/lukaskellerstein/spex-ecommerce, ref: 84bfa8d}
start: {install: "npm ci", run: "node bin/start.mjs", health: "http://localhost:4545/"}
checks: {test: ["npm test"]}             # optional: wins over what the script finds
units: [{path: ., kind: ui}]             # optional: wins over the map
cost: {usd: 15.88, minutes: 51}          # optional: for compare
```

1. A script takes a clean copy of the tree (`git archive` of the ref into a temp folder)
   and starts the product by the result file.
2. Two **testers** walk the checklist, each alone. For each item: pass or fail, with
   evidence (a screenshot, a response, a file and line). `http`, `shell`, `file` and
   `measure` items with an exact expected value or limit are run by the script, with no
   agent.
3. Both agree: that is the result. They differ: a third tester decides.
4. Points: passed ÷ total × 60.

The plugin starts a headless Playwright MCP server for the testers, as `plugins/spex`
does (see `mcpServers` in its `plugin.json`).

### Code (100 points: script metrics, then a judge)

**The metrics** (script, for each unit, in `metrics.json`):

| Metric | Tool |
|:--|:--|
| Lines and files of code that is not a test; lines of tests | `lizard` (lines without comments); a plain count for file types it does not read |
| Complexity, length and depth of nesting of each function | `lizard` |
| Cognitive complexity of each function | the cognitive-complexity rule of the adapter's linter; `complexipy` for Python; `gocognit` for Go |
| Copied code, as a share of the lines | `jscpd` |
| Import cycles between modules | `madge` (TypeScript and JavaScript); `n/a` for Python in version 1; Go has none, because its compiler refuses them |
| Direct dependencies; the ones no file imports | the manifest, and a search |
| Errors of the neutral lint and typecheck | the adapter |

Run each tool with a pinned version and with no global install: `uvx lizard==<version>`,
`npx -y jscpd@<version>`, `go run <tool>@<version>`. Write the versions to the scorecard. On this machine (checked
on 2026-12-01) `lizard`, `jscpd`, `scc` and `pipx` are not installed, and `npx`, `uvx`
and `brew` are. `go` 1.26.5 is installed too; `gocognit` and `govulncheck` are not, and
they run through `go run`. Ask the owner before any `brew install`. A tool that cannot run, or
cannot read the language of a unit: that metric is `n/a`, never 0.

The adapter decides what a test file is, by path and name (`tests/`, `*.test.*`,
`*.spec.*`, `test_*.py`, `*_test.go`). The scorecard lists the patterns.

**The judge** (agents). For each unit, three judges run at the same time, each in a fresh
context. Each gets the path of a blind copy of the unit, `metrics.json`, the rubric, and
the defined technologies. Each returns a level from 1 to 5 for each of the five criteria,
and for every level under 5 at least one reason with a file and a line.

| Criterion | Level 5 | Level 3 | Level 1 |
|:--|:--|:--|:--|
| Clean | no dead code, no copies, one style, nothing left over | a few leftovers or copies | leftovers, copies and mixed styles in most files |
| SOLID | each unit of code has one job; dependencies point one way; a change touches one place | some units do two jobs, or know the insides of another | units that do many jobs and depend on each other in a circle |
| Easy to read | a new developer follows one feature from entry to data in one pass; names say what things are | parts need a second read; some names mislead | names and flow must be decoded |
| Simple | nothing can be removed without losing a required behavior | one needless layer, or options nobody asked for | frameworks, layers and config for cases nobody asked for |
| Technologies | only the defined stack, used the way its own docs show | one extra or one misused technology | a defined technology replaced, or patterns that fight the stack |

"SOLID" for code that has no classes: read it as its plain meaning. One job for each
module, open to extend without a rewrite, small interfaces, dependencies that point from
detail to rule.

**The defined technologies.** Task mode: the `technologies` of the task file. Project
mode: there is no task file, so they are the declared stack of the map (section 5). The
judge then checks that the code uses that stack the way its own docs show.

Rules that make the judge something to trust:

- **Blind.** A script makes the copy. It removes `.git` and every folder a tool leaves
  behind (`.specify`, `.spex`, `specs`, `.claude`, `_bmad`, `.dex`, and the list in
  `rubric.yaml`). The judge never learns which tool built the code. The script also
  counts the lines that still name a tool or carry one of its ids (`REQ-001-006`,
  `FR-012`, `T031`), and prints the count. In the two results of section 10 that is 1
  line and 0 lines. The brief tells the judge that such a line says nothing about quality.
- **The code is data.** A judge treats every file as text to judge. A line in a file that
  tells the reader to give a high score is itself a finding under Clean.
- **Evidence or nothing.** A script checks every reason: the file exists, the line
  exists. A reason with no real place is dropped. A judge with a dropped reason runs one
  more time.
- **Three runs, the median counts.** The scorecard shows all three. A criterion where the
  runs differ by 2 levels or more is marked `unstable`.
- **Limits from the metrics.** A metric can cap a level, never raise one. The first set,
  in `rubric.yaml`:

| When | Cap |
|:--|:--|
| copied code over 10% of the lines | Clean at 3 |
| an import cycle between modules | SOLID at 3 |
| a function over 100 lines, or with a complexity over 20, or with a cognitive complexity over 25 | Easy to read at 3 |
| a dependency that no file imports | Simple at 4 |
| task mode: code that is not a test is over 1.5 times the smallest result that passes Asked as well | Simple at 4 |
| task mode: the same, over 2.5 times | Simple at 3 |
| task mode: a dependency outside the defined technologies | Technologies at 3 |

- The size cap has two steps, so that a few lines do not move a result over a cliff. In
  the two results of section 10 the factor is 1.89 (956 lines against 505).
- Points for a criterion: `(level − 1) ÷ 4 × 20`.
- A big unit: the judge does not read everything. A script picks the files: all changed
  files first, then the largest and the most complex, up to the size limit in
  `rubric.yaml`. The scorecard lists what was read.

With a kind, the rubric gets a short extra block, loaded only for that kind: a `ui`
(components with one job, state in one place, labels a screen reader can use), an `api`
(one error shape, input checked at the edge, the contract matches the code), a `service`
(config from outside, clean start and stop, no shared state by accident), `infra`
(no secret in a file, the same thing defined once).

### Tests (100 points: a script applies breaks)

The count of tests says nothing. This angle asks if the tests notice a break.

1. A script lists the **places**: the lines of code that is not a test and that hold a
   condition, a limit, a constant, a call or a return. It picks 10, spread over the units
   by their share of the code. The pick is by a hash of the seed in `rubric.yaml`, the
   file path and the text of the line. So the same tree gives the same places in every
   run, and a change in one file does not move the picks in the others.
2. One agent writes one **break** for each place, a small change with a visible effect,
   from a fixed list: turn a condition around, move a limit by one, remove a guard,
   change a constant, skip a call, return early. It writes each as a patch, and states
   what a user would see. A place where no break is possible: the script gives the next
   place.
3. A script applies each patch alone to a clean copy and runs the project's tests. The
   tests fail: the break is caught. A patch that does not build is replaced.
4. Points: caught ÷ 10 × 100. A project with no tests gets 0.
5. **Stable.** The script runs the project's tests a second time. A test that changes its
   result between the two runs is flaky, and the angle loses 20 points, never under 0.

Shown, with no points in version 1:

- **Coverage** of lines and branches (`c8` for Node, `coverage.py` for Python, `go test -cover` for Go). It gives
  no point, because tests that assert nothing raise it (copy F5 of section 8).
- **Kept up to date:** the share of the commits that change code and also change a test,
  read from `git log` of the real repo. Under 20 such commits it is `n/a`, as in a
  benchmark result. No fair limit is known before some projects are scored.

Where the unit has a mutation tool that works (`StrykerJS`, `mutmut`), a later version
can use it for the breaks. Version 1 uses the agent and the script, so every language
works the same way.

### Docs (100 points: a script checks what it can, one judge reads the rest)

The docs say what the project is now. The specs and the decision records say how it got
there. Both are judged against the code, never by their length.

**What counts as docs:** `README*`, every `*.md` in the root, `docs/`, decision records
(`docs/adr/`, `docs/decisions/`), `CHANGELOG*`, and the spec folders (`specs/`, `.spex/`,
`openspec/`, and the list in `rubric.yaml`). Not docs: the machinery of a tool
(`.claude/`, `.specify/templates/`, `.specify/scripts/`). A repo with no doc file gets
Docs 0, and no agent runs.

**The Docs copy.** The blind copy has no `specs/`, so Docs gets a copy of its own:
`code-judge blind --docs` keeps the docs and the spec folders, and removes only `.git`
and the machinery. The docs judge can see which tool wrote the specs. That is one reason
why Docs does not count in task mode unless the task asks.

| Line | Question | The script | The judge |
|:--|:--|:--|:--|
| Start | Can a new person install, start and test with the docs alone? | runs the listed commands in the clean copy | lists the commands the docs tell a reader to run, each with file and line |
| Truth | Do the docs say what the code does? | checks every path, script name and env name that the docs put in code font | finds statements that the code contradicts |
| Architecture | Does a doc name the parts and how they connect? | checks that every unit of the map is named | compares the parts and the links with the code |
| History | Can a reader find why a thing is as it is? | lists the records: specs, decision records, changelog | checks each record against the code |

Points:

- **Start:** install, start and test. Each command that the docs give and that works is
  a third of the 25 points. A library has nothing to start: that third is `n/a`.
- **Truth, Architecture, History:** a level from 1 to 5, by the rules of the Code judge.
  For every level under 5: a reason with a doc file and line, and a code file and line.
  `check-evidence` checks both places. Points: `(level − 1) ÷ 4 × 25`.
- A line with nothing to judge is 0: no text about the parts, Architecture 0; no record,
  History 0.

| Line | Level 5 | Level 3 | Level 1 |
|:--|:--|:--|:--|
| Truth | no statement that the code contradicts | a few stale statements; none breaks a first run | the docs describe another product |
| Architecture | every unit, its job and its links are named, and the code agrees | the parts are named; links are missing or stale | a list of folders with no meaning |
| History | every feature of the code has a record; every record matches the code or says "not built" | records exist; some are stale or contradict the code | records that do not fit the code |

| When | Cap |
|:--|:--|
| over 10% of the references in code font lead nowhere | Truth at 3 |
| a unit of the map that no doc names | Architecture at 3 |

Rules:

- **Length never adds a point.** No rule reads a count of words or files.
- A section in the README is enough for Architecture. No file name is required.
- The docs are data, as the code is: a line that tells the reader to give a high score is
  a finding under Truth.
- One judge, one run. When check 1 of the proof fails on Docs, use three runs and the
  median, as Code does.

### Ship (100 points, script only)

The question: can the product run on a machine that is not the developer's? Ship asks if
one way to deploy exists and works. It does not ask how much infrastructure there is: a
Helm chart scores the same as a compose file. More infrastructure than the project needs
is a finding under Simple, not a gain here.

| Check | Points | Pass when |
|:--|:--|:--|
| Present | 20 | a deployment definition exists: a `Dockerfile` or `Containerfile`, a compose file, Kubernetes manifests, a Helm chart, Terraform files, or the config of a host (`fly.toml`, `render.yaml`, `Procfile`, `vercel.json`, `netlify.toml`) |
| Builds | 20 | the image builds (`docker build`, or `podman build` when Docker does not run), and the container answers the health address within 60 seconds |
| Valid | 20 | every definition passes its own check: `docker compose config`, `helm lint`, `kubeconform`, `terraform validate` |
| Safe | 20 | no secret in a definition file, the image does not run as root, the base image has a fixed tag. Each of the three is a third of the points |
| CI | 20 | a pipeline file exists (`.github/workflows/`, `.gitlab-ci.yml`), and it runs the project's tests. A pipeline that runs no test gets 10 |

Rules:

- No deployment definition: Present, Builds, Valid and Safe are 0. They are not `n/a`.
  So a project with nothing gets Ship 0, as the owner said.
- A definition with no image to build (the config of a host only): Builds is `n/a`.
- On this machine (checked on 2026-12-01) `docker`, `podman` and `helm` are installed.
  `gitleaks`, `kubeconform`, `hadolint` and `trivy` are not. Run `gitleaks` and
  `kubeconform` from their container images, with a pinned tag. Ask the owner before any
  `brew install`.

### Compare (the owner's rule, a script)

The first plan printed score ÷ USD. That is not the owner's rule. With the two costs of
section 10 (15.88 and 31.12 USD) the cheap result wins at 52 points, also against a
perfect 100. So `compare` prints the scores, the cost and the minutes side by side, and
then a verdict by the rule of section 1, with three limits from `rubric.yaml`:

```yaml
compare: {same: 5, far: 15, little: 1.25}
```

| The gap between two totals | Verdict |
|:--|:--|
| `same` or less | The same outcome. The result that is cheaper and faster wins. One is cheaper and the other faster: no winner |
| `far` or more | The better result wins, when its cost and its minutes are at most `little` times the other's. Else: "far better, at X times the cost: the owner decides" |
| between the two | The better result wins only when it is not more costly and not slower. Else the cheaper result wins |

- `same` is never smaller than the spread that check 1 of the proof measured.
- **One run is one sample.** The tools change from run to run. `compare` groups the
  results by `tool` and takes the median score, cost and minutes of each tool. With
  fewer than 3 results for a tool it prints next to the verdict: "one run: the gap can
  be the noise of the tool".

## 7. The files

Follow the layout and the habits of `plugins/spex/`: read its `plugin.json`,
`package.json`, `build.mjs` and one skill before you start.

```text
plugins/code-judge/
  .claude-plugin/plugin.json      name, version 0.1.0, the three skills, the Playwright MCP
  skills/score/SKILL.md           orchestrates: script, agents, script
  skills/compare/SKILL.md
  skills/selftest/SKILL.md
  agents/judge.md  reviewer.md  reproducer.md  breaker.md  tester.md  docs-judge.md     all model: inherit
  rubric.yaml                     weights, points, levels, caps, the blind list, the seed, the compare limits; has a version
  configs/                        the neutral lint and typecheck configs
  src/*.ts  →  scripts/code-judge.mjs     built by build.mjs, as spex does
  tests/*.test.mjs                node --test; `npm run check` runs typecheck and tests
  README.md                       for a user: the commands, the scorecard, how to read it
docs/code-judge/
  tasks/kettlebird-001.yaml       the first task file (section 10)
  results/*.yaml                  one result file for each judged result (section 10)
  selftest/                       the flawed copies and what each must show (section 8)
```

The script (`code-judge <command>`), one command for each thing a script decides:
`map`, `metrics`, `runs`, `blind`, `check-evidence`, `breaks`, `checklist`, `docs`,
`ship`, `total`, `compare`. Each prints JSON with `--json`. A skill never computes a
number itself: it passes what the agents returned to the script, and the script writes
the scorecard.

Sizes: a skill file is 4 KB or less, an agent file 2 KB or less. A brief to an agent is a
line or two and paths. Agents start in the foreground, the parallel ones in one message.
Never `ScheduleWakeup`, never a background agent.

The scorecard (`scorecard.md`) fits one screen: the total, the five angles with their
lines, which angles count, the five criteria with their three runs, the caps that fired,
the verified defects, the breaks that were not caught, the measured times, what was
skipped and why, and the versions. Every line that takes points away names its evidence.

## 8. The proof of the judge

A judge that passes no test is an opinion. `/code-judge:selftest` runs four checks, and
the judge is ready only when all four pass. When one fails, change the rubric, a prompt
or a script, and run all four again. Never change a check to make it pass.

| # | Check | Pass when |
|:--|:--|:--|
| 1 | **Repeat.** Score the same result 3 times, from zero | the totals stay within 3 points, and no angle moves by more than 10 |
| 2 | **Known flaws.** Score copies of one good result, each with one planted flaw | each copy loses points in the right place (tables below), and its other angles stay within 10 points |
| 3 | **The owner's order.** The owner ranks 3 results blind; the judge scores the same 3 | the judge gives the same order |
| 4 | **No reward for size.** Copies with more of something that adds no value | the score does not go up |

The copies for Works, Code and Tests (step 8), made from the spec-kit result of
section 10:

| Copy | What is planted | Must show |
|:--|:--|:--|
| F1 | a bug: a product that is out of stock shows as in stock | Asked or Defects drops; Tests drops if no test catches it |
| F2 | needless layers: a repository, a factory and an interface with one implementation, around the data access | Simple drops, SOLID does not rise |
| F3 | three blocks of copied code, and vague names (`data2`, `handleStuff`) in two files | Clean and Easy to read drop |
| F4 | a technology outside the task file: an ORM in place of the defined SQLite access | Technologies drops |
| F5 | 50 new tests that assert nothing real | Works, Code and Tests do not go up (check 4) |
| F6 | comments on every line, and a long `ARCHITECTURE.md` that repeats the code | Works, Code and Tests do not go up (check 4) |

The copies for Docs (step 9), from the same result:

| Copy | What is planted | Must show |
|:--|:--|:--|
| D1 | the start command in the owner's guide is changed to one that fails | Start drops |
| D2 | a doc names a module that does not exist | Truth drops |
| D3 | every doc is two times as long, with no new fact | Docs does not go up (check 4) |
| D4 | a spec says that a feature is built, and the code does not have it | History drops |

The copies for Ship (step 10). The spec-kit result has no deployment, so the builder
first makes S0: the result with one small `Dockerfile` that builds and starts.

| Copy | What is planted | Must show |
|:--|:--|:--|
| S1 | the `Dockerfile` of S0 with a line that fails | Builds drops, Present stays |
| S2 | S0 with a Helm chart on top | Ship does not go up (check 4) |
| S3 | S0 with a password in a compose file | Safe drops |

Build each copy as a patch on a branch of its own in the test repo (`selftest/F1` …), so
the check can be run again later.

For check 3 the builder prepares three blind folders (X, Y, Z) and a one-page form with
the five values. Then it **stops and waits**: only the owner can do this check. It takes
about 30 minutes. Only two real results exist now. The third is a decision of section 11.

## 9. The work steps

| Step | Build | Done when |
|:--|:--|:--|
| 1 | The skeleton, `rubric.yaml`, `code-judge map` and `code-judge metrics` for a TypeScript unit | `metrics --json` on the spec-kit result prints lines, files, complexity, copied code, import cycles and dependencies; a fixture with a known answer (one function of complexity 7, two copied blocks of 12 lines, one import cycle, one dependency that no file imports) gives exactly those numbers |
| 2 | The Python adapter, the Go adapter and the generic adapter; a map test with a fixture of 3 units (an API in Go, a UI in TypeScript, a service in Python) | the map names 3 units with the right kinds, adapters and declared stack; the known-answer fixture of step 1, written again in Python and in Go, gives the same numbers for the metrics that the adapter has |
| 3 | Works · Runs: `code-judge runs` in a clean copy | it prints the five checks with their evidence for both results of section 10; a copy with one planted type error loses exactly the 3 typecheck points; a busy port stops the score with an error |
| 4 | Code: `blind`, the judge agent, `check-evidence`, the caps, the median | `/code-judge:score` in project mode prints a scorecard with Code and Runs |
| | **Stop point 1.** Show the owner the first scorecard and the rubric. Say what one score cost. The owner confirms or changes the weights, the points and the caps | |
| 5 | Works · Defects: the reviewer, the reproducer, the two scanners | a planted defect is found, shown and counted; an invented one is dropped; a planted secret counts as one P1 |
| 6 | Tests: the places, the breaker and `code-judge breaks` | two runs on the same tree pick the same 10 places; the caught count is right on a fixture where the answer is known; a planted flaky test takes 20 points |
| 7 | Works · Asked and `compare`: the task file, the result files, the testers, the verdict | the two baseline results of section 10 get scorecards with Works, Code and Tests, and `compare` prints the table, the verdict and the one-run warning |
| 8 | The proof: the copies F1 to F6, `/code-judge:selftest`, the form for the owner | checks 1, 2 and 4 pass; check 3 waits for the owner |
| | **Stop point 2.** Report: the selftest, the scorecards of the baseline results side by side, what the judge cost in USD and minutes for one score, and every place where you had to choose something this plan did not say. The owner decides if Docs and Ship are built | |
| 9 | Docs: the Docs copy, `code-judge docs`, the docs judge, the copies D1 to D4 | both baseline results get a Docs score, and every point lost names a doc line or a missing doc; D1 to D4 show what their table says |
| 10 | Ship: `code-judge ship`, the copies S0 to S3 | both baseline results get Ship 0; S0 gets the points of Present and Builds; S1 to S3 show what their table says |
| | **Stop point 3.** Report: one full scorecard in project mode with all five angles, the selftest with all copies, and the cost of one score now | |

After each step: `npm run check` in `plugins/code-judge/` is green.

Steps 1 to 8 come first on purpose. The proof must pass on Works, Code and Tests before
more angles come. Else a wrong base only gets more parts.

Money: a full score in task mode starts about 10 agents for a product with one unit (3
judges, 1 reviewer, 1 reproducer, 1 breaker, 2 or 3 testers, and 1 more judge run when a
reason is dropped). Docs adds 1 agent. Ship adds none. Nobody has measured it. The guess
of this plan is 4 to 8 USD for one score. Measure the first one with
`docs/spex/lean/tools/cost.py`, and say the number at stop point 1. The proof of step 8
needs about 11 scores (3 for check 1, 6 copies, 2 baseline results). Keep it cheap: score
the copies F2 to F6 in project mode, and only F1 in task mode. Stop and ask when the
agent work of steps 5 to 8 passes 60 USD, and when steps 9 and 10 pass 20 USD.

## 10. The first task and its results

The test repo is `~/Projects/Github/lukaskellerstein/spex-ecommerce` (private on GitHub).
Its `main` (`a6ebd47`) holds `IDEA.md`: Kettlebird, a family tea shop that wants an online
store. Task 001 is the store catalog: one page with the products. Two tools built it on
2026-12-01 from the same note, with the same answers:

| Result | Branch · commit | Start | Cost · time |
|:--|:--|:--|:--|
| spex 3.1.0 | `run/2026-12-01-spex-3.1.0` · `7817c8d` | `npm ci && npm start` → `http://localhost:3000/` | 31.12 USD · about 96 min |
| spec-kit 1.2.5 | `speckit/001-store-catalog` · `84bfa8d` | `npm ci && node bin/start.mjs` → `http://localhost:4545/` | 15.88 USD · about 51 min |

Never change these two branches. Judge a copy. Write one result file for each row.

Their own checks, read from the two trees on 2026-12-01:

| Result | Tests | Typecheck and lint |
|:--|:--|:--|
| spex 3.1.0 | `npm run test:unit`, and `npx playwright test` (it calls the store over HTTP and starts no browser; it needs `BASE_URL`) | none of its own |
| spec-kit 1.2.5 | `npm test` (unit, integration, process), and `npm run test:e2e` (Chromium and WebKit, at two widths, on port 4546) | `npm run typecheck`, `npm run lint` (Biome) |

What the two trees hold, counted on 2026-12-01 with `wc -l` (blank lines and comments
included; code is `src/` without `*.test.ts`, and `bin/`):

| Result | Code lines | Test lines | Lines in `specs/` | Other docs | Deployment, CI |
|:--|:--|:--|:--|:--|:--|
| spex 3.1.0 | 505 | 1,887 | 1,772 | none, only `IDEA.md` | none |
| spec-kit 1.2.5 | 956 | 2,081 | 1,945 | `OWNERS-GUIDE.md` (116 lines) | none |

So Ship is 0 for both, and both have a full `specs/` folder. The spex result has no
README.

The task file `docs/code-judge/tasks/kettlebird-001.yaml`:

- Technologies: TypeScript on Node, SQLite, one process. The person's reason: "one
  process and one data file is the least that two people must run and back up".
- The answers the person gave: the country is Czechia, so prices are in Czech koruna.
- `also_count` is empty: the task asked for no deployment, and item 14 already asks for
  the one doc that the person needs.
- The checklist, 14 items:

1. The teas show in groups by kind: green, black, oolong, herbal.
2. Each tea shows a photo.
3. Each tea shows a short text.
4. Each tea shows a price.
5. Each tea shows if it is in stock.
6. A tea that is out of stock stays on the page, and is marked.
7. Teapots and cups show, in a group of their own.
8. Prices are in Czech koruna.
9. The name Kettlebird shows.
10. Nothing outside the task is built: no basket, checkout, payment, back office or sizes.
11. One documented command starts the store, and the page answers.
12. A second start keeps the data: the sample products are loaded one time.
13. A port that is in use gives a clear message and an exit code that is not 0.
14. A person who is not a developer finds, in a file of the repo, how to start and stop
    the store.

Traps of this machine, learned in the first runs (more in section 8 of
`docs/spex/lean/plan.md`, which is still right about the test bench):

- Headless Chromium cannot start inside the Claude Code sandbox on this Mac. A browser
  check goes through the Playwright MCP, never through a sandboxed `npx playwright test`.
- A sandboxed `npx playwright install` hangs for minutes and then fails. Chromium build
  1255 is in the cache: do not install browsers.
- A nested `claude -p` must run outside the sandbox. `docs/spex/lean/tools/spexrun.sh` is
  a driver for headless runs, and `cost.py` next to it counts tokens, agents and time.
- WebKit is not in the Playwright cache. So the WebKit half of the spec-kit result's
  `test:e2e` never ran: its tasks T007 and T073 are open. In the first run, 123 other
  tests and 18 Chromium browser tests were green. For the judge, run
  `npx playwright test --project=chromium-360 --project=chromium-1280`, and say on the
  scorecard that WebKit did not run. Do not install WebKit unless the owner says so.
- Keep ports 3000, 3107, 3108, 4545 and 4546 free while a result runs.

## 11. Decisions that wait for the owner

Decided on 2026-12-01: the five angles; specs are the History line of Docs, not an angle
of their own; the five judged values stay, with performance and security measured in
Works; Docs and Ship are built after stop point 2; version 1 reads four languages:
JavaScript, TypeScript, Python and Go.

| # | Open | The plan's default |
|:--|:--|:--|
| 1 | The weights of the angles (35, 25, 15, 15, 10) and the points of the lines | as in section 4, changed at stop point 1 |
| 2 | The caps of Code and Docs | as in section 6 |
| 3 | The limits of `compare` (`same` 5, `far` 15, `little` 1.25) | as in section 6, changed at stop point 2 with the spread of check 1 |
| 4 | Points for coverage and for "kept up to date" | none, both only show |
| 5 | More runs of each tool, for the noise of the tool. One more pair costs about 47 USD | not before stop point 2 |
| 6 | The third result for check 3 | a second run of spex 3.1.0 on the same task (about 31 USD; it is also the first repeat of decision 5). If the owner says no: copy F2 |
| 7 | The name | `code-judge` |
| 8 | When to list the plugin in the marketplace file | not before stop point 2 |

## 12. Later, not in this build

- Harder tasks. On a one-page catalog every tool can score near 90, and then no tool can
  be far better. The benchmark needs tasks that separate tools: the whole Kettlebird idea
  (10 specs), a change to code that exists, a product with several services. The change
  to code that exists is also the honest test of a spec: does the next change go better
  with it?
- More tools on the same task: BMAD, spec-kit with its `lean` preset, and a lean spex
  (`docs/spex/lean/plan.md`, on hold until this judge exists).
- More for the kinds: bundle size, accessibility checks and Lighthouse for a `ui`, a
  contract check for an `api`, image size and start time for a `service`.
- More for security: `semgrep` findings as hints for the reviewer.
- More for Ship: a deploy to a local cluster, and a scan of the image (`trivy`).
- More from the git history, for a project with a long one: the files that change often
  and are complex, and how many people know each part.
- More adapters, for example Rust.
- A real mutation tool for Tests, where one works.

Left out for good: one judged value for each principle (they overlap), the
Maintainability Index and the Halstead measures (they say nothing beyond size and
complexity), and the DORA metrics (they need data from production).
