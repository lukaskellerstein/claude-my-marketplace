# Blind review W

- finished: 2026-12-01 15:00
- model: claude-opus-5-5
- transcript: agent-a15b68beb829f4536.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-W

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3227 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 to 3229 except 3227 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-W (Kettlebird, Hono + node:sqlite, port 3227, data in $TMPDIR/rvW.*; every server I started was stopped by its PID)

**1. Findings (worst first)**

1. **P2, the basket expires after 2 hours, but TASK says it should last until the order is placed.** `src/basket-routes.ts:18-20` and `:42-47` set `BASKET_MAX_AGE_SECONDS = 7200`. TASK 002 picks "in the visitor's browser until the order is placed". This happens when a visitor leaves and comes back more than 2 hours later, which is normal for a small shop. Effect: the basket is silently empty. The README (section 10) admits the 2 hours, citing EU cookie rules. Repro:
   `curl -s -c jar -b jar -i -X POST -H "Origin: http://127.0.0.1:3227" -d slug=sencha-kagoshima http://127.0.0.1:3227/kosik/pridat` returns `set-cookie: basket=sencha-kagoshima%3A1; Max-Age=7200; Path=/; HttpOnly; SameSite=Lax`
2. **P3, the header count includes sold-out pieces that the total leaves out.** `src/basket.ts:69` keeps a sold-out line at its amount, and `:76-78` with `:96` counts it. This happens when an item in a basket sells out. Effect: the header and the total disagree. The line is marked "Není skladem", so the effect is small. Repro:
   `curl -s -b 'basket=gyokuro:5,sencha-kagoshima:999,xx:3' http://127.0.0.1:3227/kosik` returns `Košík (17)`, the gyokuro line marked `Není skladem`, sencha with `value="12"`, and the total `2 640 Kč` (12 × 220). So 5 of the 17 pieces cannot be bought. The forged amount was also capped to the stock and the unknown slug dropped, which is correct.

No other defects found. Checked and correct:
- **Adding:** add works, including a teapot. Adding a sold-out item (gyokuro) or an unknown slug changes nothing.
- **Changing amounts:** 50 is capped to the stock of 12. Inputs -1, abc, 1.5, 1000 and empty are ignored, and 0 removes the line.
- **Removing and totals:** remove works. The total is right: 7×220 + 1290 + 120 = 2 950 Kč.
- **Odd form bodies:** a JSON body or a broken multipart body gives a 303 and no crash.
- **Cross-site forms:** a POST from another origin gets 403. A POST with no Origin also gets 403, but every browser sends Origin on a form post, so this is no defect.
- **Path traversal:** attempts on `/photos/..` give 404.
- **Backup:** the backup is made, a second one in the same minute gets `-2`, and with no data file it gives a plain error with exit code 1.
- **Stop:** Ctrl+C or SIGTERM stops the store with "Kettlebird stopped.".

**2. Not met from TASK.md:** the basket should stay until the order is placed; it expires after 2 hours (finding 1).

**3. Tests:** `npm run test:unit` ran 88 tests and all 88 pass. `npx tsc` gives no errors. I left out the Playwright e2e tests (`tests/e2e`, 2 files): they need a headless browser, which cannot start here. They would use port 3100. The server unit tests listen only on OS-assigned free ports.

**4. Ease for the owners:** easy. `README.md` gives step-by-step Terminal commands to install, start (`npm start`), stop (Ctrl+C), handle a busy port, back up (`npm run backup`, safe while the store runs), restore and swap photos, all in plain words. The owners still need Node 26 and the Terminal, and the README's design-doc links point to `docs/`, which does not exist.

**5. Size and readability:** about 820 lines of TS in `src/` (plus 293 CSS and an 81-line photo script), and about 1,260 lines of unit tests plus 189 lines of e2e. Readability 5: small single-purpose modules, pure basket functions apart from the web layer, prices in whole haléře, and short comments that explain why.
