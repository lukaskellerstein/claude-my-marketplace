# Test 1: build task T04

- finished: 2026-12-01 09:51
- model: opus
- transcript: agent-aabcc10e5b8612bef.jsonl

## Brief

```text
You are a developer on a small project. Build one task of a written plan, with its tests.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1 (a git repo).

The plan is in `specs/001-store-catalog/`:
- `spec.md`: what and why, with the decisions D1, D2, ...
- `requirements.yaml`: the records, each with acceptance scenarios.
- `tasks.yaml`: the tasks T01 to T05. Its top (approach, boundaries, design) holds for every task, and a task's `design` names decisions of `tasks.yaml`, not of `spec.md`.
- `contracts/`: the exact interfaces.

Your task: **T04** of `tasks.yaml`, and nothing else. T01 and T03 are done (`src/catalog.ts`, `src/datafile.ts`, `src/page.ts`, each with tests): read their code and use it. `public/photos/` holds the 10 SVG files of T02. T05 is not built yet: do not build it.

How to work:
- Read the record of your task (instructions, context, interfaces, done_when, paths, requirements), the top of `tasks.yaml`, and the records, decisions and contracts that it names.
- Write only the files in the `paths` of your task. Do not change the files of T01 and T03.
- No tests exist for your task, and nobody else writes them. You write the tests of your task, in the test file that its paths name. They must prove the `done_when` of the task and every acceptance scenario of the requirements that the task names, with the exact values of the records and the contracts. A scenario about a real start is proved by a real start: the test runs `npm start` as a child process, on a free port and with a data file in a new temp folder, calls it over HTTP, and stops it. Write each test so that it fails when the behavior is wrong.
- Run all tests (`npm run test:unit`) until they pass.
- No new dependency. Node v26 runs TypeScript files directly (`node file.ts`), and `node:sqlite` and `node:test` are built in. `node_modules` holds only `@playwright/test`: use no browser, and install nothing.
- Ports: never listen on 3000, 3107, 3108, 4545 or 4546 (another process on this machine may use them). A test that starts something listens on port 0, or finds a free port first. Where a record names the default port 3000 or the port 3107, prove the setting (what the code reads and would listen on), and prove a real start on a free port.
- Temp files go under `$TMPDIR`. Stop every process you start: keep its PID or child handle and kill that, because `pkill` cannot list processes in this sandbox. Do not edit `specs/`. Do not commit.

Report in at most 10 lines: the files you wrote, the tests (the command, how many, how many pass), anything of the task that you did not do, and anything in the plan that was wrong or unclear.
```

## Report

T04 is built and its tests pass: `npm run test:unit` exits 0 with 76 of 76 tests passing, 43 of them in my new test file (the rest are the T01 and T03 tests).
1. Files I wrote: `src/settings.ts`, `src/server.ts`, `src/main.ts` and `src/server.test.ts`, all under /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1. In `package.json` I only added `"start": "node src/main.ts"`. I did not change the T01 or T03 files, did not edit `specs/`, and did not commit.
2. The tests do several real `npm start` runs, each on a free port with a data file in a new temp folder, called over HTTP and stopped by killing the child's process group. Between them they check every point of done_when and REQ-001-001 to 015, 017 and 019, with the exact values from the contracts. Further tests cover the settings rules (D2), the routes (D6), a bad `PORT` giving exit code 1 with no data file, and a start from another working folder.
3. I also checked that the tests catch wrong code: six deliberate breakages in my code (paths read from the working folder, products read only once, a loose photo-name check, the query not ignored, POST served, port 0 accepted) each made at least one test fail. I put the code back afterwards and the full run is green.
4. Not done, as the plan says: the port-in-use check and the stop on SIGINT/SIGTERM. Both belong to T05, and `src/main.ts` has a marked comment where each goes.
5. Ports 3000 and 3107 are proved through the settings only: `readSettings({})` gives 3000 and `PORT=3107` gives 3107, plus a real start on a free port. Nothing listened on a forbidden port.
6. REQ-001-006 AC-2 asks for a web browser. Without one, I proved only that each photo is served as a well-formed SVG image whose title is its product's name.
7. Something I added that the plan does not ask for: if reading the products fails, `/` answers 500 instead of crashing the server. It has a test.
8. Unclear in the plan: D6 does not say whether a query on a photo address is ignored. My code strips it for every address, and no test covers it. Also, `/photos/../package.json` sent through `fetch` arrives as `/package.json`, so my tests send that path raw with `node:http`.
