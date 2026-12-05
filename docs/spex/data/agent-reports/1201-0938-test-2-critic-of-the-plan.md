# Test 2: critic of the plan

- finished: 2026-12-01 09:38
- model: opus
- transcript: agent-a23ba329812082207.jsonl

## Brief

```text
You are a critic of a plan, before anything is built. A customer wrote an idea. An analyst turned one part of it into a plan: a spec, requirement records and contracts. Developers will build exactly what the plan says, and nothing more. Your job is to find where the customer will not get what they asked for.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t2

- `IDEA.md`: the customer's words.
- `spec.md`: the plan of one part of the idea. Its sections `What` and `From your idea` say which lines of the customer this plan covers. `Not this` says what later plans cover. `Decisions` holds what the analyst decided, with reasons.
- `requirements.yaml`: the records, each with acceptance scenarios. The developers and the tests follow these.
- `contracts/`: the exact interfaces.

How to work: for each line of the customer that this plan covers, imagine the finished result exactly as the records and the contracts describe it, with nothing added. Then ask: would the customer say "yes, that is what I meant"?

Report, short and exact:
1. At most 8 gaps, worst first. For each: the customer's words (quoted), what the plan gives for them (with the record id or the decision id), what the customer would miss, and how sure you are (high, medium, low).
2. At most 5 decisions of the plan that can hurt the customer later through how the thing works (not a missing feature). For each: the decision id, and the case in which it hurts.
3. One line: is the plan ready to build, or must the analyst change it first?

Do not report style or wording. Do not report a thing that `Not this` gives to a later plan. If the plan is sound, say so plainly: do not invent gaps. Change no file. You need no tool but reading these files.
```

## Report

Critique of plan 001 "Store catalog" (spextests/t2)

The plan is sound for most of the customer's lines it covers. Grouping, the fifth group, the photo, short text and price on each product, In stock / Out of stock, one start command and one data file are all covered, consistent and testable. The gaps sit in "a store for our customers" (who reads it and what it looks like) and in "two people must be able to run it".

1. Gaps, worst first

1) Customer's words: "A store for our customers" (and the Q1 answer: they sell in Czechia).
   - Plan: D12 makes every word English, and D16 writes prices as "1290 CZK". D12's only reason is "your text is in English". It was decided by the agent, and it was not revisited when Q1 moved the shop from the draft's Germany to Czechia. Nobody asked the customer.
   - What the customer misses: a page their Czech buyers can read. The group names, "In stock" and all the short texts are in English. The usual Czech price form would be "1 290 Kč". Czech consumer law probably requires consumer information in Czech; this needs checking.
   - How sure: medium.

2) Customer's words: "two people must be able to run it".
   - Plan: REQ-001-012 to REQ-001-019. Only REQ-001-018 (port in use) requires any output. No record says that the start prints the store's address, which data file it uses, or that it just created a new file from the 10 sample products.
   - What the customer misses: owners with no developer get a terminal with no required line. If DATA_FILE is mistyped, or a backup is restored to the wrong place, the sample store comes up with no warning.
   - How sure: medium.

3) Customer's words: "We have no developer … two people must be able to run it".
   - Plan: D2 relies on Node 26 running .ts files and node:sqlite with no flag. Constraints say package.json names no Node version. No record pins a version (for example an engines field) or makes an older Node stop with a clear message. Success counts "2 commands", but no record covers installing Node.
   - What the customer misses: an owner on an older Node, or after a later Node update, gets a stack trace instead of a store.
   - How sure: medium.

4) Customer's words: "A store for our customers. People see our teas…".
   - Plan: contracts/store-page.md says "Other markup (style, layout…) is free". No record covers the look, phone width or photo size.
   - What the customer misses: a page that looks like a shop and works on a phone. An unstyled page with photos at full file size passes every record.
   - How sure: medium.

5) Customer's words: "Each tea has a photo".
   - Plan: REQ-001-006 and REQ-001-007 check only one img per product, alt = name, a /photos/ path, an image/ content type, at least 1 byte and not broken.
   - What the customer misses: a picture of that tea. One placeholder image reused for all 10 products passes.
   - How sure: low to medium, because the seed is sample data the human accepted (Q2).

2. Decisions that can hurt later

- D6 (a start uses an existing data file "as it is"): the file carries no schema version, and the contract does not let a start change it. Two cases:
  - 007 (a hidden flag), 009 (sizes) and 003 (orders) must add tables and columns to the owners' 001 file. They either break the contract or upgrade a file that holds real orders with no version to go by.
  - Together with D18 (the file lives in the app folder), a missing file silently becomes a new sample store. After a fresh checkout or a restore to the wrong path, orders from 003 on go into the new file while the real one sits unused.
- D18 / REQ-001-016 (backup = copy the file while the store is stopped): the owners must take the store down to make a backup. A copy made while it runs, or after a crash or power cut with no Ctrl+C, can miss the newest writes if SQLite keeps them in a -wal side file. Only a clean Ctrl+C stop is tested. From 003 on, this loses orders. Nothing offers a backup that works while the store runs.
- D5 / start.md ("photo … kept in the repo") against REQ-001-016 ("a copy of the data file is a full backup"): photos live outside the data file. When 007 adds a tea with its photo, one of two things happens:
  - The photo is stored outside the file, and a restore from the backup shows broken images.
  - The photo goes into the file while the seed photos stay in the repo, so photos live in two places.
  001 does not say what a product's photo is in the data file (a path or the image bytes).
- D15 (the "100 g" is only in the free short text, not a field next to the price): two cases.
  - When owners edit a text in 007 and drop "A 100 g pack.", "189 CZK" no longer says what quantity it buys.
  - When 009 brings sizes, every tea text that says "A 100 g pack." is wrong next to the 50 g and 250 g prices.

3. Verdict: the analyst must change it first, but only a little. Ask the customer the store's language (D12), require a start message (address, data file, and a notice when a new file is made from the samples), pin the Node version with a clear error, give the data file a schema version (D6), and decide where a product's photo lives. Everything else is ready to build.
