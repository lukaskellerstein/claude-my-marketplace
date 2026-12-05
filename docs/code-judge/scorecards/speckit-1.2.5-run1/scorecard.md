# code-judge · speckit-1.2.5-run1

**Total 81.3 / 100** · task mode · task kettlebird-001 · commit 84bfa8d66904 · 2026-12-01

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 85.7 | 35 | yes | asked 55.7/60 · defects 15/25 · runs 15/15 |
| Code | 70 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 10/20 · simple 15/20 · technologies 15/20 |
| Tests | 90 | 15 | yes | breaks 90/100 |
| Docs | 87.5 | 15 | no | start 25/25 · truth 25/25 · architecture 18.8/25 · history 18.8/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 13 of 14 items pass
- defects: 0 P1, 2 P2 shown; 0 findings that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- asked ✗ K13 A port that is in use gives a clear message and an exit code that is not 0 — It holds for the store two times on port 4750: the second one printed "The store cannot start, because another program already uses http://localhost:4750. …" and ended with exit code 1 (the same through the launcher, and when another program listens on 127.0.0.1). It does not hold when another progr … → evidence/asked/t1-K13.txt
- defect P2 The launcher never repairs a packages folder that a cut-off first install left behind (Start Kettlebird.command:22) → evidence/defects/ROO-1.txt
- defect P2 A program on the IPv6 side of the port is not seen, so the store says it runs but localhost shows the other program (src/config.ts:45) → evidence/defects/ROO-2.txt
- measured, no points: install 0.7 s · start 0.3 s · response 0.6 ms · memory 111.9 MB · 18 tests

## Code
- unit . — ui, node, 771 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - src/catalog/groups.ts:5 the field place is read by no code, the order of the groups comes from the order of the list
  - solid: runs 4 4 4 → level 4
    - src/db/migrations.ts:53 migrate does two jobs - it decides the schema version and it also reads and checks the sample files from disk, so the db folder depends on the samples folder and on a folder path
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/samples/check-samples.ts:32 has complexity 26; src/samples/check-samples.ts:32 has cognitive complexity 42
    - src/samples/check-samples.ts:79 the shape of the error line is decided by looking if the text starts with has - a reader must decode this, and a new text can break it silently
  - simple: runs 4 4 4 → level 4
    - src/catalog/price.ts:15 a minus sign and a trunc for prices below 0 or with decimals, which the sample check and the table CHECK both forbid
  - technologies: runs 4 5 4 → level 4
    - src/web/app.ts:5 Hono and @hono/node-server are added to the defined stack (TypeScript on Node, SQLite, one process) for two routes and one static folder - used the way its docs show, but one extra technology

## Tests
- breaks: 9 of 10 breaks caught
- missed B01 src/samples/read-samples.ts:44 — changed a constant, a photo file that cannot be read gives empty bytes in place of nothing; a user would see: when a sample names a photo file that is missing, the start message says the photo "is not a JPEG, PNG, or WebP image", not that it "is not in samples/photos" → evidence/breaks/B01.patch
- coverage, no points: npm test: 97.3% lines, 91.6% branches; npx playwright test --project=chromium-360 --project=chromium-1280: 100% lines, 66.7% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✓ · test ✓
- truth: level 5
- architecture: level 4
- history: level 4
- architecture: specs/001-store-catalog/plan.md:155 against tests/fixtures/sample-sets.ts:1 the tree names fixed folders tests/fixtures/samples-*/ and the code has none; this helper writes each sample set to a temp folder (only a note in tasks.md line 434 says so)
- history: specs/001-store-catalog/contracts/operator.md:26 against Start Kettlebird.command:35 the contract of the launcher says only to run node bin/start.mjs; the launcher runs it in the background and passes INT, TERM and HUP on with traps, and no record tells of this

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- 48 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-fable-5-2
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
