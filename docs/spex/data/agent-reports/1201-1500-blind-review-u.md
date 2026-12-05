# Blind review U

- finished: 2026-12-01 15:00
- model: claude-opus-5-5
- transcript: agent-a53e586cc06e1e95c.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-U

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3225 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 to 3229 except 3225 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-U (Kettlebird, Node 26 + node:sqlite, no runtime packages)

1. Findings (worst first). The code is solid: escaping, CSP, a cross-site form check, body size limits, path traversal, clamping to stock and bad input all behaved correctly when I ran them. I found no P1.

- **P2: TASK deviation, the basket expires after 2 hours.** `src/basket.ts:16` (`BASKET_MAX_AGE_SECONDS = 2*60*60`), used at `src/basket.ts:67`.
  - When: a visitor leaves the basket for more than 2 hours (lunch, overnight).
  - Effect: the basket is gone. TASK picks "in the visitor's browser until the order is placed". The builder chose 2 hours on purpose (README.md:7-13 gives an EU-cookie reason) but did not keep the TASK pick.
  - Evidence: `curl -s -i -X POST -d product=1 http://127.0.0.1:3225/basket/add` returns `Set-Cookie: basket=1:1; Path=/; Max-Age=7200; HttpOnly; SameSite=Lax`. I did not wait out the 2 hours.

- **P3: a quantity of 10000 or more silently drops the line.** `src/basket.ts:48` reads at most 4 digits (`/^(\d{1,9}):(\d{1,4})$/`), but `setQuantity` and `addToBasket` (`src/basket.ts:85-100`) only clamp to stock.
  - When: a product's stock is 10000 or more and the visitor sets 10000 or more. Seed stocks are at most 40, so this only happens with a large stock.
  - Effect: the cookie is written as `1:10000`, read back as empty, and the line disappears from the basket.
  - Evidence: a script calling `setQuantity([{productId:1,quantity:5}], {stock:20000,...}, 10000)` printed `after set: 1:10000  re-read from cookie: []`.

- **P3: adding an out-of-stock or already-maxed item gives no message.** `src/app.ts:67-69`. The server just redirects to `/#product-N` and the basket is unchanged.
  - When: only with a crafted request or an outdated page. The UI hides the button for out-of-stock items and shows "That is all we have." when the stock is all in the basket.
  - Effect: the visitor sees nothing happen. The block itself is correct.
  - Evidence: `curl -X POST -d product=2 .../basket/add` returns `303 Location: /#product-2` with `Set-Cookie: basket=; Max-Age=0`.

Checks that came out correct:
- add, and add again (1:2 to 1:3)
- add at stock (9:3 stays)
- set 100 is clamped to 24
- set 0 removes the line
- set -1, 1.5 or empty gives 400
- set on a product not in the basket changes nothing
- remove, and removing the last line deletes the cookie
- unknown id gives 404
- product=abc gives 400
- a JSON body gives 415
- a request with Origin or Sec-Fetch-Site from another site gives 403
- a 5 KB body, plain or chunked, gives 413
- GET on a form URL gives 405
- path traversal gives 404
- garbage cookie gives 200 (ignored)
- basket page with ids 1:2, 2:1 (out of stock), 9:5 (stock 3), 10:1 and 777 (gone): 777 drops out, item 2 shows "Out of stock now. The total does not count it.", item 9 shows "We have only 3", and the total is 4 168 Kč, which is correct.
- prices show as "189 Kč" and "1 190 Kč"
- groups come in the order green, black, oolong, herbal, Teapots and cups
- `npm run backup` while the store runs made a readable copy with 10 products.

2. Not met from TASK.md: the basket does not stay "until the order is placed"; it expires after 2 hours without a change.

3. Tests: `node --test "test/*.test.ts"` ran 66 tests, 66 passed. I left out the Playwright e2e tests (`e2e/*.spec.ts`, 2 files, port 4391) because a headless browser cannot start in this sandbox. Typecheck was not run.

4. Ease of running for two non-developers: good. `README.md` explains start (`npm start`), stop (Ctrl+C), backup (`npm run backup`, optionally to a USB folder), restore, reset, and common errors in plain words. It only needs Node 26 and no install.

5. Code size: about 960 lines in `src/` (13 files), about 625 lines of unit tests plus 171 of e2e. Simplicity and readability: 5. Small single-purpose modules, no runtime dependencies, and clear comments that explain why.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-U. My temp data is in a new folder under $TMPDIR (rvU.*). Every server I started was killed by its PID.
