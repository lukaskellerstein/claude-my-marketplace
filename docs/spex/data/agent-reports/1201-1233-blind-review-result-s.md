# Blind review: result S

- finished: 2026-12-01 12:33
- model: claude-opus-5-5
- transcript: agent-af3995086d8b32240.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-S

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3223 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 and 3222 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-S (Kettlebird: catalog and basket; Node 24, node:sqlite, the basket kept in a cookie)

1. Findings. I found no P1 or P2 defects. Everything I ran gave the right result.
   - P3, src/render.ts:84-91 with src/basket.ts:62. When a basket already holds as many of a product as are in stock (for example `basket=2:7`, and Dragon Well has a stock of 7), its card on the catalog still shows "Add to basket". Clicking it does nothing and says nothing; the basket page alone shows "Only 7 in stock".
     Commands: `curl -s -b "basket=2:7" -X POST -d id=2 -D - -o /dev/null http://127.0.0.1:3223/basket/add` gave `Set-Cookie: basket=2:7` (unchanged), and the card shows "In basket: 7" with the button still there.
     The effect is harmless: nobody can go over the stock.
   - Checked and correct: listed here so the comparison shows what was tried.
     - Catalog: five groups in this order: Green, Black, Oolong, Herbal, Teapots and cups. Prices in Kč, including "1 290 Kč" and "349,50 Kč". Out-of-stock products are marked "Out of stock" and have no add button. All 12 images return 200.
     - Basket changes:
       - Adding a product works.
       - Adding an out-of-stock product (id 3) is refused, and so is setting its amount with update.
       - Adding an unknown id (999) is ignored.
       - Setting an amount of 100 when 7 are in stock caps it at 7.
       - Changing an amount works, and so does taking a product out.
       - The total was right: 3×320 + 7×450 = 4 110 Kč, and 3 150 Kč after the remove.
     - Bad input changes nothing: quantity -1, quantity 1.5, id "abc".
     - Refused requests:
       - A POST with a foreign Origin gets 403.
       - A GET on /basket/add gets 405, and DELETE on / gets 405.
       - A body over 1 KB gets 413.
       - Image path traversal (`..%2f..%2fpackage.json.svg`) gets 404, and a malformed URL gets 404.
     - A tampered cookie `3:5.2:999.9999:1.1:0` is cleaned to `3:5.2:7`. The sold-out line stays in the basket and is left out of the total.
     - Ctrl+C or SIGTERM stops the store cleanly and closes the database.

2. Not met from TASK.md: none. The pictures are SVG drawings, not photos, which is acceptable for seed sample data.

3. Tests:
   - `node --test "test/**/*.test.ts"`: 65 tests, 65 pass. They only listen on port 0 (a free port), so I left none out.
   - `npx tsc --noEmit`: clean.
   - I did not run the Playwright e2e tests (`npm run test:e2e`, 2 spec files), because they need a browser.

4. Running the store: easy. `README.md` is written for non-developers and covers installing Node 24 and `npm install`, `npm start`, stopping with Ctrl+C, a busy port, and backup and restore as one file (`data/kettlebird.db`, copied while the store is stopped). It also says how to start again from the sample products. SQLite runs without WAL, so copying that one file is a safe backup.

5. Code size and readability:
   - Lines of code without tests: about 833 (src: server 316, render 189, basket 145, catalog 111, db 72).
   - Lines of tests: about 957 (721 unit, 236 e2e).
   - Readability: 5. Five small modules with pure basket functions, short doc comments on each, no runtime dependencies, and careful input checks without needless layers.
