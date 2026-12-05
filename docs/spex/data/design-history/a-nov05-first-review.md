
===== 2026-11-05T14:16
The design is sound, and the token saving is real. It comes from two places: each fresh agent starts with a base context about 7 times smaller, and three model runs (analyze, checklist, constitution) become one script. Four holes must be closed before you build: approved records cannot be immutable while clarify and review loop back into them, evidence keyed by `HEAD` means nothing on a dirty tree, three reads have no size cap, and the quick path lets the living truth drift.

---

## 🟡 WARNINGS

- The outside token test (3.80M, 2.15M, 1.88M, 0.23M) has no source I can find. I searched the web for it. Link it or drop the paragraph.
- In Dex auto mode, gate 1 is a policy flag and every question gets its default. Nobody reads the spec before the build. Make `spex archive` print every `by: default` answer so gate 2 sees them.
- Eight source claims in the README are wrong or point at the wrong place. The table in ⚪ DETAIL lists them. Fix them before the README becomes the thing people cite.
- All your Dex and spec-kit size numbers held when I measured them. Keep them.

---

## 🟠 PROBLEMS

Worst first. Each line names the hole and my fix.

1. **Immutable approved records break the loops.** Research, review and sync all send work back to clarify after gate 1. A changed answer must then edit an approved record. Rule: text is frozen only once the record is on `main`. On the branch, clarify edits the record and sets it back to `draft`. That is exactly what `check --base main` already tests. nex does the same (ADR-018 and ADR-012 edit approved records in a spec PR).
2. **`spex done` keys evidence by `HEAD`, but implement never commits.** On a dirty tree, `HEAD` does not name the code that was tested. Key evidence by `HEAD` plus a hash of `git diff` and untracked files, or make `spex run` refuse a dirty tree.
3. **Three reads have no cap.** Task `context` has no byte limit, `review` reads one diff for the whole feature, and `tests` writes every test of a 49-record feature in one run. Add `limits.context_kb` and `limits.diff_kb`, and run `tests` per task, with `spex show --tests <task>`.
4. **The quick path makes the living truth drift.** A `skip_spec` fix changes behavior that `spex index` never learns. Have `quick` write one `unwanted-behavior` record instead. It costs about 10 lines and keeps the index true.
5. **The design has no home.** `plan.md` and `data-model.md` are gone, and `approach` is 10 lines. For Dex 015, that was 38 KB of modules, entities and flows. Add a structured `design:` block to `tasks.yaml` (`modules[]`, `data[]`, `decisions[]`), and let `spex show <task>` print only the parts the task's `paths` touch.
6. **A record superseded inside the same feature still needs a task and a passing test.** Coverage rule 3 and `spex run` do not know about it. Treat a record that a sibling record supersedes as retired for coverage and tests.
7. **A wrong acceptance test has no fix path.** `implement` reports a `concerns`, but a `fix` task cannot write under `protected`. Add a review route `test-bug` that re-runs `/spex:tests` for one scenario id.
8. **Records lost their provenance.** nex has `provenance` and `created`. Add one field `source` (`brief#L12`, `Q1`, `assumption`) so a reviewer sees which records nobody asked for.
9. **`verify` repeats `spex.yaml`.** Let the script compose `fast_checks` plus `acceptance_cmd` with the task's ids. Keep `verify` for extras only.
10. **`scope` is free text.** `export`, `exports` and `csv` become three capabilities. Seed `scopes[]` in `spex.yaml` and warn on a new one.
11. **Line limits are easy to game.** A 15-line `instructions` block with 300-character lines passes. Use bytes.
12. **One-shall and one-duty regexes can cause check-fix loops.** nex never turned one-duty on. Ship both as warnings, measure false positives on FEAT-142 and a converted Dex spec, then make them errors.
13. **`spex run --expect fail` must tell an assertion failure from a crash.** A test that fails on an import error also "fails first".
14. **`NNN` numbers collide across branches.** Two branches both create `008-`. Have `spex new` scan remote branches, or accept a slug-only folder name.
15. **Small inconsistencies.** `cannot-verify` is missing from the review verdict enum. `method: measure` is new in spex, not in nex (nex has `inspection`, `analysis`, `demonstration`). `STATUS` has five values, the README credits Superpowers' four.

---

## ⚪ DETAIL

### Will it save tokens?

Yes, in direction and in size. The saving has two mechanisms, and only one is a sure thing.

| Per implement run, Dex 015 | spec-kit in Dex | spex (design) |
|:--|:--|:--|
| Prompt text | 12.8 KB | 3 to 6 KB |
| Spec read at start | 192 KB | 1 to 3 KB (`spex show`) |
| Code context | by exploration | `context` files, uncapped |
| Base context in tokens | about 51k | about 7k if `context` stays under 20 KB |
| Fresh runs per feature | 12 phases | 12 tasks |

The base context is sent again on every turn, so a 40-turn run pays it 40 times. That is where the 7× sits. The second mechanism is fewer model runs: `analyze`, `checklist` and the constitution stage become `spex check`, and `tests` and `review` read slices, not folders.

What can eat the saving:

- A `context` list of 80 KB brings the base back to spec-kit size. Problem 3.
- Every failed `spex check` round costs one full turn. Problem 12.
- `specify` itself saves little. A 49-record `requirements.yaml` is about 35 KB, close to the 53 KB `spec.md`. The saving starts at `plan`.

The build plan's cost test (step 4) is the right proof. Make it count input tokens with cache reads, turns per run, and `spex check` rounds. Add a converted Dex 015 spec as a fixture next to FEAT-142. FEAT-142 has 8 records. 015 has 49. The big case is the one that matters.

### YAML or Markdown

My pick: YAML for the two record files, Markdown for everything a person reads. The reasons:

- A program checks `requirements.yaml` and `tasks.yaml` and prints slices of them. YAML with a JSON Schema does that with no parser of your own. OpenSpec's Markdown route needs 1,601 lines of parsers plus 3,100 of validation and merge, and it still breaks on heading shapes.
- `brief.md`, `research.md` and `contracts/*.md` are read by people and never parsed. Markdown is right there.
- The implicit-type risk is real but small. Load YAML with the core schema (js-yaml `CORE_SCHEMA`, or `yaml` with `schema: 'core'`). Then `no` stays a string and dates stay strings. Only `007` still needs quotes. Write that loader choice into the spec, because it is the actual fix.
- JSON is the alternative. It has no implicit types and models write it well, but multi-line `instructions` and `then` fields become ugly, and people review these files. Keep JSON for `--json` output only.
- One more option worth a line: let the skill hand records to `spex add --stdin` and let the script serialize and assign ids. Then the model never writes YAML by hand. It costs one tool call per batch. I recommend it for v2, not v1.

### Claims to fix in the README

| README says | The source says | File |
|:--|:--|:--|
| implement reads six files every run | only tasks.md and plan.md are required, the rest and constitution.md "if exists" | spec-kit `templates/commands/implement.md:91-97` |
| analyze matches "by keyword" | ids first, keyword second | spec-kit `analyze.md:110-112` |
| Superpowers skill size cap | cap is 20,000 bytes because Claude Code truncates there | superpowers `tests/skill-size/test-skill-size.sh:16` |
| scripted done gate in subagent-driven-development | it lives in executing-plans, SDD has no script gate | superpowers `skills/executing-plans/scripts/task-done` |
| 14.5M to 32.2M tokens per run | one eval, two versions of one skill, not a range | superpowers `docs/superpowers/specs/2026-06-09-sdd-task-scoped-review-dispatch-design.md:39-42` |
| OpenSpec has about 4,600 lines of Markdown parsing | 1,601 lines of parsers, 4,729 with validation and merge | OpenSpec `src/core/parsers/` |
| BMAD compile-epic-context, sprint_plan.py | deleted from the tree, git history only | BMAD commits `6eebb9d8`, `b2791fbd` |
| BMAD quick path on three facts | docs say intent gaps, irreversible actions, footprint. The skill uses "100 lines or fewer" | BMAD `skills/bmad-build/customize.toml:37-44` |
| personas add about 2 KB | persona 0.3 KB, activation boilerplate 5 KB | BMAD `skills/bmad-agent-dev/SKILL.md` |
| "a record never changes after approval" from nex | nex edits approved records in place in spec PRs | nex ADR-018:86-93, ADR-012:80-82 |

The 4 KB hook claim is exact: 4,027 to 4,048 bytes per command, 21 to 50 percent of each prompt. The lean preset is 3,735 bytes. The `lint_spine.py` quote, the "stale on arrival" quote, and the "LOAD IT" quote all exist as written.

### What spex drops from nex

Dropped on purpose and fine: `test_refs` (replaced by test names), `budget` (replaced by `limits`), `slices` (replaced by `parallel_group`), task statuses `running`, `too_big`, `failed`.

Dropped and worth bringing back: `provenance` and `created` (problem 8), `measure.percentile` for latency records, and the file-level `interfaces[]` declaration, which the README's rule 11 assumes but the record table does not show.

nex's checker has one rule spex lacks: with `--refs`, a cross-feature `conflicts-with` target may live on an open spec branch, not only on disk. `spex index` must look at remote branches too, or conflicts between two open features go unseen until merge.

### Rule 6 is correct

The Claude Code docs confirm it: with `disable-model-invocation: true` the description is not in context, and the full skill loads only when invoked. After compaction, each invoked skill is re-attached with its first 5,000 tokens. A 6,000-byte skill is about 1,500 tokens, so it never truncates.

### What the sources keep that spex drops, and why that is fine

- spec-kit `quickstart.md`: the acceptance tests are the runnable check. Fine.
- spec-kit checklists ("unit tests for requirements"): `spex check` takes the mechanical half, `clarify` the meaning half. Fine.
- Superpowers systematic-debugging: `quick` reproduces first. Say "root cause before fix" in one line there.
- BMAD compile-epic-context (800 to 1,500 tokens of compiled context per epic): `spex show` is the same idea. Fine.
- OpenSpec scenario-loss check on `MODIFIED`: `supersedes` avoids the merge. Fine, once problem 6 is fixed.

I can write these fixes into the README as a v0.2 if you want, or publish this review as a page for others to read.

> Shape: FINDINGS. Why: I reviewed and changed no project file.
===== 2026-11-05T14:21
Short answer: yes, it keeps the clarity, if you build it as "move the text, do not delete it". My measurement on Dex 015 shows that an implement phase points at 5 to 41 KB of the 186 KB it reads today. The other 80 to 95 percent is noise for that phase. The risk is not in the smaller context. It is in the selection: whoever picks the slice can forget something. The design must make that failure loud and cheap to fix, and today it makes it silent.

---

## 🟡 WARNINGS

- The numbers below come from one feature (015) and from prose pointers like "research R3" and "data-model.md § Picker decision". Treat them as a direction, with about 20 percent error.
- Rule 1 as written ("Nothing else from `specs/`") turns a missed pointer into a silent mistake. The model cannot pull what it does not know exists. Change it to "nothing else by default", with a named way to pull more.

---

## 🟠 PROBLEMS

Where clarity can really drop, and the fix for each.

1. **The plan's pointers are a single point of failure.** If `plan` forgets to list a contract in `context`, `implement` builds without it and never knows. Fix: `spex show <task>` includes the structured parts on its own: the task's records and scenarios, `boundaries`, every `unknowns[].decision`, and the design slice for the task's `paths`. The plan only adds code files.
2. **A pointer in prose is not a pointer the script can check.** Add a `spex check` rule: every id, file or section that `instructions` names must be in `context`, or be a record id. That is what BMAD's `lint_spine.py` does for its own ids.
3. **A task sees no neighbors.** Today a phase sees all 126 tasks and keeps names in line with them. In spex a task sees only itself. Fix: `interfaces.consumes` must match an earlier task's `produces`, checked by the script, and every shared value gets one name in `instructions`.
4. **The "why" leaves the context.** Today `research.md` loads with its rejected options, which is where a model picks a rejected option by mistake. In spex only the decision line loads. That is a gain, but keep one "why" clause in `unknowns[].decision`, and let `implement` read the `ref` section on demand.
5. **Pulling more must be allowed, cheap, and counted.** Give `implement` three pull commands (`spex show REQ-007-003`, `spex show --design`, `spex show --decisions`) and make it list every pull in the run report. The cost test then shows which pulls are frequent, and `plan` learns to include them. That feedback loop is what keeps clarity over time.
6. **Records can lose the flow a story told.** Three scenarios do not always carry what a user story said in prose. Keep `brief.md` as the narrative, put a `source` pointer on every record, and let `tests` see the feature `goal`.

---

## ⚪ DETAIL

### What one phase really needs, Dex 015

Today every implement run loads the same 186 KB. This is what each phase points at, counting its own tasks, the research sections, data-model sections, contracts, decisions and user stories it names.

| Phase | Tasks | KB it points at | Share of the 186 KB |
|:--|--:|--:|--:|
| 1 | 12 | 34 | 18% |
| 2 | 24 | 21 | 11% |
| 3 | 20 | 41 | 22% |
| 4 | 11 | 29 | 16% |
| 5 | 13 | 14 | 8% |
| 6 | 6 | 12 | 6% |
| 7 | 3 | 20 | 11% |
| 8 | 6 | 14 | 8% |
| 9 | 3 | 5 | 3% |
| 10 | 8 | 12 | 6% |
| 11 | 8 | 27 | 15% |
| 12 | 12 | 31 | 17% |

The mean is about 22 KB. The phase that needs the most still needs under a quarter of what it reads. So the information is not lost when you load the slice. It was already selected. The tasks file names it with 25 research pointers, 15 contract pointers, 13 quickstart pointers, 8 decision pointers and 6 data-model pointers. Spec-kit cannot act on those pointers, because prose has no ids to slice by. So it loads everything. That is the whole reason for the size, not a belief that the model needs it all.

### Why the big context also causes mistakes

The question has a second half: does less context cause errors? The evidence says the big context causes its own.

- Your own Dex README says a single session degrades after about 100K tokens. The 015 implement run starts at about 51K before it reads any code.
- `research.md` is 58 KB of options, most of them rejected. A model with all of it in context can pick the rejected one. A decision line cannot.
- The paper your 016 brief cites found that a judge with the full artifacts and the diff still accepted real regressions 44 percent of the time. More text did not make the judge right.
- BMAD retired its generated project docs as "large, unverified, stale on arrival: the kind of context that makes agents worse".
- Superpowers measured plans with decisions only at about a third of the tokens, with the same blind-judged quality. One report, so a direction, not a proof.

### Where clarity per token goes up

Spex does not only remove text. Each record carries more decision per byte than an FR sentence, because the checker forces it: one `shall`, one duty, real values in every scenario, a `measure` for every number, no banned words, no placeholders. A model reading REQ-007-002 with its scenario knows the exit code and the file state. A model reading "FR-012: the CLI MUST handle existing files appropriately" knows nothing.

The second gain is the safety net that spec-kit did not have. Tests and review run per requirement id. A wrong decision shows up as a failed acceptance test or a `missing` verdict, not as a quiet drift that the model ticked as `[X]`.

### How to prove it in the cost test

Add two metrics next to the token count:

- **Context sufficiency:** per implement run, the number of `needs-context` statuses, pulls with `spex show`, and reads outside `context`. If pulls are frequent, fix `plan`, not the cap.
- **Quality:** the acceptance result and the review verdicts, the same as for spec-kit.

If spex uses fewer tokens and the pull count stays low with the same acceptance result, the clarity held. If pulls are high, the pointers are weak, and that is a plan skill problem, which is cheap to fix.

> Shape: FINDINGS. Why: I measured and changed nothing.