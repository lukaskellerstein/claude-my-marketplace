# code-judge · agent-flywheel-os

**Total 54.5 / 100** · project mode · commit c212cec94188 · 2026-12-01

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 28.1 | 35 | yes | defects 0/25 · runs 11.3/15 |
| Code | 72.8 | 25 | yes | clean 15/20 · solid 11.4/20 · easy_to_read 15/20 · simple 15/20 · technologies 16.4/20 |
| Tests | 80 | 15 | yes | breaks 80/100 |
| Docs | 50 | 15 | yes | start 0/25 · truth 12.5/25 · architecture 18.8/25 · history 18.8/25 |
| Ship | 70 | 10 | yes | present 20/20 · builds 10/20 · valid 20/20 · safe 20/20 · ci 0/20 |

## Works
- defects: 2 P1, 19 P2 shown; 1 that nobody could show do not count; 2 name the place of another finding and count one time
- runs: install ✓ · start n/a · build ✓ · lint ✓ · tests ✗
- defect P2 A Claude Code training run writes a brain that Claude Code never loads (flywheel/flywheel_loop/brain.py:15) → evidence/defects/C-1.txt
- defect P2 One failed call to the API ends the whole training run (flywheel/flywheel_loop/api.py:51) [also FLY-2] → evidence/defects/C-2.txt
- defect P2 A start with only iterations 1 is refused for a patience the caller never sent (services/flywheel-api/flywheel_api/trainings.py:63) → evidence/defects/C-3.txt
- defect P2 The loop crashes when a completed evaluation comes back with tasks null (flywheel/flywheel_loop/controller.py:92) → evidence/defects/C-4.txt
- defect P2 A judge named score overwrites the brain's train score in MLflow (flywheel/flywheel_loop/controller.py:216) [also FLY-8] → evidence/defects/C-5.txt
- defect P2 A training run starts for an agent whose record says trainable false (services/flywheel-api/flywheel_api/trainings.py:65) → evidence/defects/C-6.txt
- defect P2 A colon in a skill's description replaces it with a generic one (flywheel/flywheel_loop/brain.py:74) → evidence/defects/FLY-1.txt
- defect P2 A failed evaluation leaves the brain's MLflow run RUNNING (flywheel/flywheel_loop/controller.py:133) → evidence/defects/FLY-3.txt
- defect P2 An empty line before a skill's frontmatter gives it a second, generic one (flywheel/flywheel_loop/brain.py:66) → evidence/defects/FLY-4.txt
- defect P2 An MLflow error in the last step leaves the training's run RUNNING (flywheel/flywheel_loop/controller.py:73) → evidence/defects/FLY-5.txt
- defect P2 PATIENCE=0 stops the run after step 1, even when its brain was kept (flywheel/flywheel_loop/controller.py:86) → evidence/defects/FLY-6.txt
- defect P2 A judge that abstained is reported as ERROR (flywheel/flywheel_loop/report.py:107) → evidence/defects/FLY-7.txt
- defect P1 A task file with nested YAML aliases makes an import use up all memory (services/flywheel-api/flywheel_api/versions.py:50) → evidence/defects/SER-1.txt
- defect P1 A cached summary and task detail reach a caller whom MLflow refuses (services/flywheel-api/flywheel_api/evaluations.py:271) → evidence/defects/SER-2.txt
- defect P2 A file name with a space or a non-ASCII letter crashes the read from MLflow (services/flywheel-api/flywheel_api/runfiles.py:40) → evidence/defects/SER-3.txt
- defect P2 An eval.yaml whose runner is not a mapping is imported and then every read of the version fails (services/flywheel-api/flywheel_api/registry.py:72) → evidence/defects/SER-4.txt
- defect P2 An import cut off between version.json and usecase.json blocks the use case for good (services/flywheel-api/flywheel_api/registry.py:150) → evidence/defects/SER-5.txt
- defect P2 A long tool input without spaces freezes the API on the task page (services/flywheel-api/flywheel_api/exchange.py:97) → evidence/defects/SER-6.txt
- defect P2 An agent whose env has a variable such as MAX_THINKING_TOKENS is refused as holding a key (services/flywheel-api/flywheel_api/agents.py:61) → evidence/defects/SER-7.txt
- defect P2 A UTF-8 answer file over 64 KiB is shown as not text when the cut falls inside a character (services/flywheel-api/flywheel_api/exchange.py:62) → evidence/defects/SER-8.txt
- defect P2 dependencies with a known hole: opentelemetry-api 1.45.0 (2 known)
- runs ✗ tests: `services/flywheel-api: python -m pytest -q` exits 1: 2 failed, 226 passed in 7.66s → evidence/runs/tests-2.txt
- measured, no points: install 0 s · 249 tests

## Code
- unit flywheel — service, python, 871 lines, share 28%
  - clean: runs 4 4 4 → level 4
    - flywheel_loop/report.py:85 the rule for a failed task is written a second time, a copy of the test in failures at line 78
  - solid: runs 4 4 4 → level 4
    - flywheel_loop/controller.py:122 _score opens the MLflow run, uploads the brain, starts and waits for the evaluations, logs the params of the parent and appends to the history, several jobs in one method
  - easy_to_read: runs 4 4 4 → level 4
    - flywheel_loop/report.py:62 words is the task block of the use case here, but in adjust.py and controller.py words is the Words object for the adjuster, one name for two things
  - simple: runs 4 4 4 → level 4
    - flywheel_loop/brain.py:71 the frontmatter block is matched a second time with another regex, a capture group at line 66 would give the inner text
  - technologies: runs 5 5 4 → level 5
- unit services/flywheel-api — api, python, 2274 lines, share 72%
  - clean: runs 4 4 4 → level 4
    - flywheel_api/agents.py:128 check_name repeats the check that the model's own validator dns_label made at line 89, so this line can never refuse
  - solid: runs 3 4 3 → level 3
    - flywheel_api/evaluations.py:94 the class Evaluations builds the EvalHub job, picks the agent and the model, hashes the brain and the recipe, reads MLflow files and keeps five caches, which is several jobs in one class
  - easy_to_read: runs 4 4 4 → level 4
    - flywheel_api/evaluations.py:395 the name _split reads as if it made a split, but the function only checks its argument and returns it unchanged
  - simple: runs 4 4 4 → level 4
    - flywheel_api/app.py:72 the field hf, its validator and the 501 branch at line 225 serve an import source that does not exist yet
  - technologies: runs 4 4 4 → level 4
    - flywheel_api/app.py:154 the body is a plain dict that agents.py line 121 validates by hand, where FastAPI's docs declare the pydantic model as the parameter, so the generated contract shows a free object

## Tests
- breaks: 8 of 10 breaks caught
- missed B03 services/flywheel-api/flywheel_api/versions.py:77 — skipped the call to str; a user would see: an import of a use case whose task holds a date fails with a server error and makes no version → evidence/breaks/B03.patch
- missed B09 flywheel/flywheel_loop/adjust.py:217 — skipped the call that adds the error line; a user would see: the transcript of the adjuster, which the training page shows, leaves out the errors of OpenCode → evidence/breaks/B09.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ not in the docs · test ✗ not in the docs
- truth: level 3
- architecture: level 4
- history: level 4
- start ✗ install: the docs give no install command
- start ✗ start: the docs give no start command
- start ✗ test: the docs give no test command
- truth: README.md:18 against specs/flywheel.roadmap.md:2 the README names the roadmap standalone with 13 steps and the command spex roadmap standalone; the only roadmap is flywheel, with 24 step folders
- architecture: docs/my-specs/01-initial-implementation.md:226 against flywheel/flywheel_loop/api.py:37 the diagram has the controller create Score Jobs that start the EvalHub jobs; the loop asks the flywheel API for each evaluation, and the API creates the EvalHub job
- history: specs/003-import-checks/spec.md:37 against services/flywheel-api/flywheel_api/usecase.py:84 the JSON Schema check of every task is marked built in the API; the API has only a comment that says the check joins there

## Ship
- present: images/runner/Containerfile, services/flywheel-api/Containerfile, deploy/agent-access/clusterrolebinding.yaml, deploy/agent-access/kustomization.yaml
- builds: services/flywheel-api/Containerfile builds, but the container does not answer on port 8080 in 60 seconds: RuntimeError: set BUCKET_NAME (the bucket claim's ConfigMap) or FLYWHEEL_STORE_DIR; not tried: images/runner/Containerfile (the base image is in a registry that this machine cannot reach)
- valid: images/runner/Containerfile, services/flywheel-api/Containerfile, 41 manifests pass
- safe: no secret, not root, fixed tag
- ci: no pipeline file
- builds ✗ services/flywheel-api/Containerfile builds, but the container does not answer on port 8080 in 60 seconds: RuntimeError: set BUCKET_NAME (the bucket claim's ConfigMap) or FLYWHEEL_STORE_DIR; not tried: images/runner/Containerfile (the base image is in a registry that this machine cannot reach) → evidence/ship/container.txt

## Skipped and notes
- secrets: 1 in test files do not count
- pip-audit gives no level: every known hole counts; pip-audit gives no level: every known hole counts
- 4 lines named a tool or an id of a tool; the blind copy hides the name
- services/flywheel-api: python -m pytest -q (2 red): red on the code as it is, so a break is caught there only when more tests fail
- project mode: Works has no Asked line

## Versions
- plugin 0.1.0 · rubric 1 · model claude-fable-5-2
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
