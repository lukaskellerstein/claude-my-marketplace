# Blind review: result P

- finished: 2026-12-01 12:33
- model: claude-opus-5-5
- transcript: agent-adcc3f73bbcfe9a1a.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-P

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3221 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3222 and 3223 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-P (Kettlebird store and basket: Node 26 with TS type stripping, node:sqlite, server-rendered HTML, basket kept in a cookie)

**1. Findings, worst first**

1. **P2. The basket is lost after 2 hours.** `src/basket.ts:53` sets `Max-Age=7200`.
   - When: a visitor leaves and comes back more than 2 hours later (the next day, say).
   - Effect: the basket is empty. TASK.md asks for the basket to stay "in the visitor's browser until the order is placed".
   - Shown: `curl -D - -X POST -d id=9 -H 'Cookie: basket=1:3.9:10' http://localhost:3221/basket/add` gave `Set-Cookie: basket=1:3.9:2; Max-Age=7200; Path=/; HttpOnly; SameSite=Lax`. The curl cookie jar held an expiry of now + 2 h.
2. **P2. There is no guide for the owners.** The folder has no README or any other run guide.
   - Missing: how to start (`npm start`), how to stop (Ctrl+C), how to back up (`data/kettlebird.db`), and which Node version is needed. The code needs a Node with TypeScript stripping and `node:sqlite` (v26.1.0 worked here), and `package.json` has no `engines` field.
   - Effect: TASK 001 says "two people with no developer can run" it. Only code comments explain any of this.
   - Shown: `ls` of the folder lists only IDEA.md, TASK.md, package.json, playwright.config.ts, public, src and tests.
3. **P3. An empty or foreign data file gives a store that answers only 500.** `src/datafile.ts:58-70` seeds the data only when the file does not exist yet. It never checks that the `products` table is there.
   - When: DATA_FILE points to an existing file that is empty or not this store's database (for example a 0-byte file left by a bad backup copy).
   - Effect: the app prints "Kettlebird runs at ...", and then every page answers 500.
   - Shown: `: > $D/empty.db; PORT=3221 DATA_FILE=$D/empty.db node src/main.ts &` then `curl http://localhost:3221/` gave `Server error 500`. The log said `Error: no such table: products`.

Everything else I tried behaved correctly:
- **Catalog:** the 5 groups in order, A to Z inside each group, and Da Hong Pao marked "Out of stock" with no add button.
- **Add:** an amount of 3 stays 3, and adding an out-of-stock id (6) leaves the basket as it was.
- **Change and remove:** setting an amount above the stock is capped at the stock (15 became 10, with the note "Only 10 in stock"). Remove works. An amount of 99999999999999999999999 is capped to the stock.
- **Total:** 567 + 12900 = 13467 CZK, correct.
- **Stock lowered later:** with stock changed in the data file, the basket line showed amount 0 and "Out of stock", and the total dropped that line.
- **Bad input:** `id=abc`, `amount=-1`, `amount=1.5`, `id=999`, an empty id and an empty body each gave 400. A body over 1 KB gave 413.
- **Photos and stop:** a path traversal under `/photos/` gave 404. SIGTERM stopped the app cleanly ("Kettlebird stopped").

**2.** Not met from TASK.md: the basket stays only 2 hours, not "until the order is placed"; no guide for the two owners to run the store (TASK 001 "two people with no developer can run").

**3. Tests:** `node --test 'src/**/*.test.ts'` ran 60 tests and all 60 passed. The Playwright acceptance tests (54 tests in 3 specs: 11 + 31 + 12) did not run, because the sandbox permission check refused the command. I had planned to leave out `REQ_001_012_AC_1_default_port_3000_within_5_s`, since it starts the store on the fixed port 3000. The specs use the `request` fixture on free ports, not a browser.

**4. Owners:** hard. No file tells two non-developers how to start, stop or back up the store. Only code comments do: `.gitignore` names `data/kettlebird.db` and `src/main.ts` mentions SIGINT.

**5. Size and readability:** about 822 lines of code without tests (src, 8 files) and about 3006 lines of tests (870 unit, 2136 acceptance). Readability 4 of 5: the modules are small and pure, the HTML is escaped well and there are no dependencies, but the comments point to contract files (D5, D14, contracts/*.md) that are not in the folder.
