---
source: ["IDEA.md#kettlebird--our-online-store", "IDEA.md#what-we-want", "IDEA.md#what-we-do-not-know"]
---
# 001 Store catalog

## Why

- Kettlebird sells tea, teapots and cups, but a customer cannot see what is for sale, or if it is in stock, without an email or a call.
- Every order goes by email or phone into a notebook.
- This is the first page of the store, and the app that every later spec builds on.

## What

- A visitor sees the teas, grouped by kind: green, black, oolong, herbal.
- Each tea shows a photo, a short text, a price, and if it is in stock.
- The app runs in a way that two people with no developer can run.
- Teapots and cups show too, in a fifth group after the four kinds of tea (D3).
- Every price is in Czech koruna, written as 189 CZK (D13, D16).
- One command starts the store. The first start fills the data file with the products of the seed file; every later start keeps the data file as it is (D5, D6).

```mermaid
flowchart TD
  start["A person starts the store with one command"] --> file{"Is there a data file?"}
  file -- "no, the first start" --> seed["A new data file gets the 10 products of the seed file"]
  file -- "yes" --> keep["The data file stays as it is"]
  seed --> up["The store answers at http://localhost:3000"]
  keep --> up
  visit["A visitor opens the store page"] --> up
  up --> groups["5 groups, in order: Green, Black, Oolong, Herbal, Teapots and cups"]
  groups --> card["Each product: its photo, its short text, its price in CZK, and In stock or Out of stock"]
```

## Not this

- No basket, checkout or payment: 002, 003, 004. No sizes: 009.
- No back office: 006 signs in, 007 changes the teas, 008 shows the orders (by agent: 006 only signs in, and its Not this sends the teas to 007 and the orders to 008).
- No hosting, no domain, no go-live: this is a test project, and the store runs on the developer machine (you, 2026-12-01, the list question 1=B).
- No search, no filter, and no page of its own for one product: your text asks for the teas on one page, grouped by kind (by agent).

## From your idea

- the name: Kettlebird — our online store ← IDEA.md#L1 (you) → REQ-001-002
- Kettlebird is a small family business ← IDEA.md#L3 (you) → no record: it says who the shop is, and asks for no behavior
- We sell loose-leaf tea, and a few teapots and cups ← IDEA.md#L3-L4 (you) → REQ-001-003, REQ-001-004
- Today people order by email or by phone, and we write every order into a notebook ← IDEA.md#L4-L5 (you) → no record: it says how orders go today; the orders are built by 003 and 008
- We want a simple online store instead ← IDEA.md#L5 (you) → REQ-001-001
- (left out: a heading, "What we want"; its lines are in the notes 001 to 010) ← IDEA.md#L7 (you) → no record: a heading, with no behavior
- A store for our customers ← IDEA.md#L9 (you) → REQ-001-001
- People see our teas, grouped by kind: green, black, oolong, herbal ← IDEA.md#L9-L10 (you) → REQ-001-003, REQ-001-004, REQ-001-005
- Each tea has a photo, a short text and a price ← IDEA.md#L10 (you) → REQ-001-006, REQ-001-007, REQ-001-008, REQ-001-009
- it shows if we have it in stock ← IDEA.md#L10-L11 (you) → REQ-001-010, REQ-001-011
- (left out: a heading, "What we do not know"; its lines are in 001, 003 and 004) ← IDEA.md#L23 (you) → no record: a heading, with no behavior
- We have no developer, and we do not know which technology to use ← IDEA.md#L25 (you) → no record: the technology is a decision (D2), with no behavior of its own
- Whatever you build, two people must be able to run it ← IDEA.md#L26-L27 (you) → REQ-001-012, REQ-001-013, REQ-001-014, REQ-001-015, REQ-001-016, REQ-001-018

## Who

- **A visitor**: a customer of Kettlebird, in a web browser, on the store page. No account and no sign-in.
- **The two owners**: they start and stop the store with one command, and back it up by a copy of its one data file while it is stopped. Before 007 they change no product: the seed file sets the first ones.
- **The later specs**: 002 to 010 add to this app, its data file and its products (the basket, the checkout, the payment, the back office, the sizes).
- Surfaces: the store page (UI, at the address "/", with the photos it shows), the start command (CLI), and the seed file of the first products. contracts/store-page.md and contracts/start.md say what each one does.

## Constraints

- The repo has no app yet: package.json has one script, "test:acceptance", and one package, @playwright/test 1.65.1 (package.json:4-9, package-lock.json:12-13).
- The acceptance tests live in tests/acceptance and reach the store at the address in BASE_URL (playwright.config.ts:6, playwright.config.ts:9, .spex/config.yaml:3).
- Script tests use HTTP only, never a browser; a check that needs a browser is a session test with the Playwright MCP (.claude/rules/browser-tests.md:19-22). So what a visitor reads must be in the page the server sends.
- The code of the app goes under src/ (.spex/config.yaml:10).
- A new worktree runs npm ci one time (.spex/config.yaml:23), so every package the store needs is in package.json and package-lock.json.
- Two worktrees can run at the same time and want the same port (.claude/rules/worktree.md:53).
- Node v26.1.0 is on the developer machine. It runs a .ts file as it is (its TypeScript feature is "strip"), and it has SQLite built in (node:sqlite loads with no flag and no warning): checked with node -e on this machine, 2026-12-01. package.json names no Node version.
- .gitignore keeps node_modules, .env, dist and build out of git, and names no data file yet (.gitignore:8, .gitignore:13, .gitignore:16-17).
- No hosting: the store runs on the developer machine (Not this, you).

## Success

- From a fresh checkout, 2 commands, the install (npm ci) and the start (npm start), bring the store up, and the store page answers at http://localhost:3000 within 5 seconds of the start.
- The store page shows the 10 products of the seed file in 5 groups, in this order: Green, Black, Oolong, Herbal, Teapots and cups, with 2 products in each group.
- Each of the 10 products shows its photo (the address of the photo answers with an image), its short text, its price in CZK (from 109 CZK for Peppermint to 1290 CZK for the Cast-iron teapot), and either "In stock" or "Out of stock": 9 "In stock" and 1 "Out of stock" with the seed file.
- After a stop and a start, the store page shows the same 10 products, and while the store is stopped all its data is 1 file, outside git.
- Any address of the store other than "/" and the 10 photos answers with status 404.

## Alternatives

- A hosted shop service, where a company runs the store for a monthly fee. Why not: no hosting, the store runs on the developer machine (Not this, you), and the notes 002 to 010 build the basket, the checkout and the back office in this repo.
- Python, or another runtime, with its own web framework. Why not: the repo runs Node and Playwright already (package.json:7-8), and a second runtime is one more thing two people must install and keep up to date.
- A database server, PostgreSQL for example, in place of one SQLite file. Why not: one more program to start, update and back up; the Node on this machine has SQLite built in (Constraints).
- A static page made from the seed file, with no server. Why not: 003 saves orders and 007 changes products, which needs a server that keeps data, so 002 would have to replace it.
- Prices in euro, the pick of the draft. Why not: you sell in Czechia, in koruna (D13).
- Pick: one Node.js app in TypeScript, with its data in one SQLite file (D2), and every price in CZK (D13).

## Open questions

- None. Question 1, the country, is answered: Czechia, koruna (D13). The draft settled the technology (D2), teapots and cups (D3), a product that is not in stock (D4), and the first products (D5).

## Decisions

- D1 The seed file of the first teas holds one price and one stock for each tea, and no sizes (by agent, high). Why: sizes are 009's ("No sizes: 009" under Not this), so a 50 g or 250 g price or stock here would build part of 009; 009 sets the prices and stock of its 50 g and 250 g sizes itself, not from this file.
- D2 The store is one Node.js app in TypeScript, which Node runs as it is, with no build step, and it keeps all its data in one SQLite file, through the SQLite that Node has built in (by agent, high). Why: the repo runs Node and Playwright already (package.json:7-8); the Node v26.1.0 on this machine runs .ts files and SQLite with no flag (Constraints); one process and one file is the least that two people must start and back up (IDEA.md#L26-L27). The other ways are under Alternatives.
- D3 Teapots and cups show on the store page in a fifth group, "Teapots and cups", after Green, Black, Oolong and Herbal (by agent, medium). Why: you sell them (IDEA.md#L3-L4); "Teapots and cups have no sizes" (IDEA.md#L21) says the store sells them; and the notes 002 and 007 pick them for the basket and the back office.
- D4 A product with a stock of 0 stays on the store page and shows "Out of stock"; a product with a stock of 1 or more shows "In stock"; the page shows no count (by agent, high). Why: "it shows if we have it in stock" (IDEA.md#L10-L11) asks if, not how many, and a tea that leaves the page when it sells out hides that the shop sells it.
- D5 The seed file holds 10 products: Sencha and Gunpowder (Green), Assam and Darjeeling (Black), Tieguanyin and Da Hong Pao (Oolong), Chamomile and Peppermint (Herbal), a cast-iron teapot named "Cast-iron teapot" and a porcelain cup named "Porcelain cup" (Teapots and cups). Da Hong Pao has a stock of 0, each other product a stock of 10. Each has a short text, and a photo made for this repo, not taken from the web. The prices are in CZK (D14), with the amounts of D15 (by agent, medium). Why: before 007 there is no way to add a product; a test project needs sample data that fills every group and shows both stock marks; a photo from the web needs the leave of its owner.
- D6 On its first start, the store fills a new data file from the seed file; every later start keeps the data file as it is and does not read the seed file again (by agent, high). Why: from 003 on the file holds the orders, and from 007 on the changes of the owners; a restart must not undo them.
- D7 The data file stays out of git (by agent, high). Why: from 003 on it holds the names, addresses and emails of customers, and git keeps every version of a file for good.
- D8 The store page comes from the server with every product in it, so it shows all of them with JavaScript off (by agent, high). Why: script tests use HTTP only (.claude/rules/browser-tests.md:19), so a request must read what a visitor sees; and a page with no build step is one thing less for two people to run.
- D9 The store answers at http://localhost:3000; a PORT setting gives it another port (by agent, medium). Why: two worktrees can run at the same time (.claude/rules/worktree.md:53), and the tests take the address from BASE_URL (playwright.config.ts:9).
- D10 Inside a group, the products are in A-to-Z order by name (by agent, medium). Why: a fixed order a visitor can scan, with no field the owners must keep.
- D11 Each photo has the name of its product as its alternative text (by agent, high). Why: a visitor who cannot see the photo, and a request that reads the page, both know whose photo it is.
- D12 The words of the store are in English (by agent, medium). Why: your text is in English (IDEA.md).
- D13 Kettlebird sells in Czechia, and every price of the store is in Czech koruna, CZK (you, question 1). Why: your answer. The draft picked Germany and the euro; you sell in Czechia. The checkout (003) ships only inside Czechia.
- D14 The 10 sample products of the seed file get their prices in CZK (you, question 2: the pick, and you said ok). Why: the store sells in koruna (D13), so the sample prices are in koruna too.
- D15 The seed prices are Peppermint 109 CZK, Chamomile 119 CZK, Gunpowder 149 CZK, Assam 159 CZK, Sencha 189 CZK, Porcelain cup 199 CZK, Tieguanyin 229 CZK, Darjeeling 249 CZK, Da Hong Pao 349 CZK and Cast-iron teapot 1290 CZK. The price of a tea is for one 100 g pack, and the short text of each tea says so (by agent, medium). Why: sample values for a test project, each one different, so a check finds a price that sits on the wrong product; a tea price with no amount does not tell a visitor what it buys, and 100 g is where 009 puts the one price of a tea when sizes come (specs/009-tea-sizes-store/spec.md, Open questions). contracts/start.md holds the full seed: name, group, short text, price and stock.
- D16 A price shows as a whole number of koruna, a space and CZK, with no mark between the thousands: 189 CZK, 1290 CZK (by agent, medium). Why: your answer names the currency CZK, and the words of the store are English (D12); a comma marks the decimals in Czechia and the thousands in English, so with no mark no reader takes 1290 CZK for 1.29.
- D17 The one command that starts the store is npm start, in the folder of the store, after npm ci one time; Ctrl+C stops it (by agent, high). Why: npm comes with Node (D2), the worktree setup runs npm ci already (.spex/config.yaml:23), and a script in package.json is the one place npm looks for it.
- D18 The data file is data/kettlebird.db in the folder of the store; a DATA_FILE setting names another file (by agent, medium). Why: the owners back up one file they know by name (Who); a test, or a second copy of the store, starts on a file of its own and leaves the owners' data alone.
- D19 Any address the store does not have answers with status 404 (by agent, high). Why: there is no page of its own for one product, no search and no filter (Not this); each later spec adds its own addresses.
- D20 When the port is in use at the start, the store stops with exit code 1 and a message that names the port (by agent, medium). Why: two worktrees can want the same port (Constraints), and an owner with no developer must read what is wrong and what to change (D9).
