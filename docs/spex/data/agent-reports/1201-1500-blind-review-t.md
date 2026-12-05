# Blind review T

- finished: 2026-12-01 15:00
- model: claude-opus-5-5
- transcript: agent-a8403a9470389ce1e.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-T

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3224 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 to 3229 except 3224 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-T (Kettlebird, TypeScript on Node 26 with node:sqlite, HTML rendered on the server, basket kept in a cookie)

**1. Findings.** I found no P1 defect. Prices, stock, the basket total, the CSRF check, input checks and escaping all held up under curl.

- **P2: the basket is lost after 2 hours.** `src/app.ts:49` (`BASKET_MAX_AGE = 2 * 60 * 60`), used at `app.ts:174`.
  - When: a visitor puts teas in the basket and comes back more than 2 hours after the last change.
  - Effect: the basket is gone. TASK.md's pick says the basket stays "in the visitor's browser until the order is placed". The builder chose 2 hours on purpose (comment about EU cookie consent), but that contradicts the stated pick.
  - Command: `curl -s -D - -o /dev/null -d product=2 http://127.0.0.1:3224/basket/add | grep -i set-cookie`
  - Output: `Set-Cookie: basket=2:1; Path=/; Max-Age=7200; HttpOnly; SameSite=Lax`
- **P3: a failed seed leaves the store empty for good.** `src/server.ts:12-15`.
  - When: the first start, if the seed data is broken (a bad category or a missing photo file).
  - Effect: the migration commits in its own transaction, then the seed throws. On the next start `from` is 1, so the seed never runs again and the store stays empty until someone deletes `data/kettlebird.db`.
  - Not reproduced: it needs a broken seed file, and I changed no file in the folder.
- **P3: adding fails without a message.** `src/app.ts:116-119`.
  - When: a POST to `/basket/add` for an out-of-stock or unknown product id.
  - Effect: the store answers with a 303 redirect and the basket stays the same, with no message. The normal UI hides the button for out-of-stock teas, so this is harmless.
  - Command: `curl -d product=3 .../basket/add` (gunpowder, stock 0) gives `303 /#product-gunpowder`, and the cookie stays the same.

What I ran with curl that worked correctly:
- Adding twice gives `1:2`. With a teapot added, the total is `1 868 Kč` (2 × 189 + 1 490).
- Setting the amount to 50 when only 30 are in stock leaves the cookie at `1:50`, but the page shows "We have only 30." and a total of `7 160 Kč`.
- Removing a line works.
- Bad input is refused with 400: `product=abc`, `quantity=-1`, `quantity=1.5`, `product=0`, `quantity=abc`.
- A POST with a foreign Origin gets 403. A GET on `/basket/add` gets 405.
- Path traversal (`/..%2fpackage.json`) and an oversized photo id both get 404.
- A tampered cookie `1:999|abc|0:1|99999:5` is cleaned to 99, capped to the stock of 30, total `5 670 Kč`.
- A tea that goes out of stock while it is in the basket stays in it, marked "Out of stock now. It is not in the total.", and the total leaves it out.
- The catalog shows the four kinds plus "Teapots and cups", out-of-stock items marked, prices like `1 490 Kč`.
- Ctrl+C / SIGTERM shuts the server down cleanly.

**2.** Not met from TASK.md: the basket does not stay "until the order is placed"; it expires 2 hours after the last change. Everything else is met.

**3. Tests.**
- `npm test` (node:test): 97 tests, 97 pass. It listens on port 0, so no fixed port.
- `npx tsc`: clean.
- I left out the Playwright suite (`npm run test:e2e`, 2 specs on port 4310) because a headless browser cannot start in this sandbox.
- I did not run `npm run backup`: it writes into `backups/` inside the project folder, which I was told not to change. I read its code instead; it uses `node:sqlite` `backup()`, which is safe while the store runs.

**4. Running it.** Easy. `README.md` gives the owners step-by-step Terminal instructions for start (`npm start`), stop (Ctrl+C), backup (`npm run backup`), restore and reset, plus a table for common errors. They still have to install Node and use the Terminal.

**5. Size.**
- Code without tests: about 1 090 lines in `src/`, plus 33 in `scripts/` and 40 of SQL (CSS and seed SVGs not counted).
- Tests: about 905 lines of unit tests and 215 of e2e.
- Simplicity and readability: 5/5. The modules are small and clear (basket logic, views, an escaping `html` tag, numbered migrations), with no runtime dependencies and comments that explain why.
