# Test 1: build task T03

- finished: 2026-12-01 09:41
- model: opus
- transcript: agent-af111b9e3c013e6e0.jsonl

## Brief

```text
You are a developer on a small project. Build one task of a written plan, with its tests.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1 (a git repo).

The plan is in `specs/001-store-catalog/`:
- `spec.md`: what and why, with the decisions D1, D2, ...
- `requirements.yaml`: the records, each with acceptance scenarios.
- `tasks.yaml`: the tasks T01 to T05. Its top (approach, boundaries, design) holds for every task, and a task's `design` names decisions of `tasks.yaml`, not of `spec.md`.
- `contracts/`: the exact interfaces.

Your task: **T03** of `tasks.yaml`, and nothing else. T01 is done (`src/catalog.ts`, `src/datafile.ts`, with tests): read its code and use it. `public/photos/` holds the 10 SVG files of T02. T04 and T05 are not built yet.

How to work:
- Read the record of your task (instructions, context, interfaces, done_when, paths), the top of `tasks.yaml`, and the records, decisions and contracts that it names.
- Write only the files in the `paths` of your task. Do not change the files of T01.
- No tests exist for your task, and nobody else writes them. You write the tests of your task, in the test file that its paths name. They must prove the `done_when` of the task and every behavior that its instructions and contracts state, with the exact values of the plan. Write each test so that it fails when the behavior is wrong.
- Run all tests (`npm run test:unit`) until they pass.
- No new dependency. Node v26 runs TypeScript files directly (`node file.ts`), and `node:sqlite` and `node:test` are built in. `node_modules` holds only `@playwright/test`: use no browser, and install nothing.
- Ports: never listen on 3000, 3107, 3108, 4545 or 4546 (another process on this machine may use them). A test that starts something listens on port 0, or finds a free port first.
- Temp files go under `$TMPDIR`. Stop every process you start. Do not edit `specs/`. Do not commit.

Report in at most 10 lines: the files you wrote, the tests (the command, how many, how many pass), anything of the task that you did not do, and anything in the plan that was wrong or unclear.
```

## Report

T03 is built, and all tests pass: `npm run test:unit` and `node --test src/page.test.ts` both exit 0.

**Files written** (only the two in T03's paths; T01's files and `specs/` are unchanged, nothing committed):
- `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1/src/page.ts`: `formatPrice` and `renderStorePage`, as T03's instructions and `contracts/store-page.md` say, plus a short inline style for the grid.
- `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1/src/page.test.ts`

**Tests:** `npm run test:unit` runs 33 tests and 33 pass (19 of them are new in `page.test.ts`). They read the page with a small strict HTML parser written in the test file, since no dependency is allowed. They use the exact values of the plan, written out in the test rather than taken from SEED:
- the group order and the A-to-Z lists
- all 10 prices, from 109 to 1290 CZK
- the 10 photo paths
- Da Hong Pao as the only "Out of stock"
- no stock count (a stock of 4817 appears nowhere on the page)
- all 5 sections even when a group is empty, and sorting by `localeCompare(other, "en")` rather than by code point
- each of `& < > " '` escaped in the name, the short text and the photo
- no script and no address on another site, and the input list left unchanged

To check that the tests fail when the code is wrong, I ran each of 28 broken versions of `page.ts` against them in `$TMPDIR` (for example: no escaping, wrong sort, no sort, wrong stock boundary, a thousands mark in the price, a missing h2 or alt). Every one made at least one test fail, and the temp folder is deleted.

**Not done:** nothing of T03 is left out.

**Plan gaps (unclear, not wrong):** the contract shows no `<!doctype html>` and no `<meta name="viewport">`; I added both, which the contract allows. T03 says nothing about a product whose group is not in GROUPS; the page leaves it out. The photo name is HTML-escaped but not URL-encoded, which is fine for names that follow D4's lowercase-and-dashes rule.
