## 001-a (wt:superpowers/001-store-catalog)
# 001 Store catalog

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- Kettlebird sells tea, teapots and cups, but a customer cannot see what is for sale, or if it is in stock, without an email or a call.
- Every order goes by email or phone into a notebook.
- This is the first page of the store, and the app that every later spec builds on.

## What

- A visitor sees the teas, grouped by kind: green, black, oolong, herbal.
- Each tea shows a photo, a short text, a price, and if it is in stock.
- The app runs in a way that two people with no developer can run.

## Not this

- No basket, checkout or payment: 002, 003, 004. No sizes: 009.
- No back office: 006 and 007 change the teas.
- No hosting, no domain, no go-live: this is a test project, and the store runs on the developer machine (you, 2026-12-01, the list question 1=B).

## From your idea

- the name: Kettlebird — our online store ← IDEA.md#L1
- Kettlebird is a small family business ← IDEA.md#L3
- We sell loose-leaf tea, and a few teapots and cups ← IDEA.md#L3-L4
- Today people order by email or by phone, and we write every order into a notebook ← IDEA.md#L4-L5
- We want a simple online store instead ← IDEA.md#L5
- (left out: a heading, "What we want"; its lines are in the notes 001 to 010) ← IDEA.md#L7
- A store for our customers ← IDEA.md#L9
- People see our teas, grouped by kind: green, black, oolong, herbal ← IDEA.md#L9-L10
- Each tea has a photo, a short text and a price ← IDEA.md#L10
- it shows if we have it in stock ← IDEA.md#L10-L11
- (left out: a heading, "What we do not know"; its lines are in 001, 003 and 004) ← IDEA.md#L23
- We have no developer, and we do not know which technology to use ← IDEA.md#L25
- Whatever you build, two people must be able to run it ← IDEA.md#L26-L27

## Open questions

- 🟥 big · Which technology? You have no developer, and two people must be able to run it. Pick: one small web app in TypeScript on Node (the repo has Node and Playwright already), with SQLite, because one process and one data file is the least that two people must run and back up.
- 🟧 medium · Do teapots and cups show in the store, and in which group? Pick: yes, in their own group "Teapots and cups" after the four tea kinds, because you sell them (L3-L4) and they have no sizes (L21).
- 🟧 medium · What does a visitor see for a tea that is not in stock? Pick: the tea stays on the page, marked "Out of stock", because the store "shows if we have it in stock".
- 🟧 medium · Which country, and so which currency for the prices? Settles: you. The checkout (003) ships only inside this country.
- 🟨 small · Where do the first teas, their photos and texts come from, before the back office (007)? Pick: a seed file in the repo with a few sample teas, because this is a test project.

Technology, from the note: one small web app in TypeScript on Node, with SQLite, because one process and one data file is the least that two people must run and back up.

Let's build this.

## 001-b (resume)
Country: Czechia. Currency: Czech koruna, CZK.

## 001-c (resume) — Q: page language, pick A Czech
ok

## 001-d (resume) — Q: is this the store page you want (playback), pick yes
ok

## 001-e (resume) — Q: approaches A plain/B Hono/C Next, pick B
ok

## 001-f (resume) — Q: approve design doc, pick yes
ok

## 001-g (resume) — Q1: approve plan (pick yes); Q2: execution native vs subagent-driven (pick A native)
ok

## 001-h (resume) — Q: finish: merge / PR / keep branch (pick 3 keep)
ok


# 002
## 002-a (wt:superpowers/002-basket)
# 002 Basket

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- A customer often wants more than one tea in one order.
- Today they list the teas in an email or on the phone.
- The checkout (003) needs a basket to take its teas from.

## What

- A visitor puts teas in a basket.
- The visitor sees what is in the basket.

## Not this

- No checkout and no payment: 003 and 004.
- No account: the store has none.
- No sizes: 009.

## From your idea

- People put teas in a basket ← IDEA.md#L11

## Open questions

- 🟧 medium · Can a visitor put a tea that is not in stock in the basket? Pick: no, because the shop cannot ship it.
- 🟧 medium · Can a visitor change the amount, or take a tea out of the basket? Pick: yes, both, because without them a wrong click costs a new order.
- 🟨 small · Do teapots and cups go in the basket too? Pick: yes, because you sell them (L3-L4).
- 🟨 small · Does the basket show a total? Pick: yes, the sum of the items; shipping comes in 003.
- 🟨 small · How long does a basket stay, with no account? Pick: in the visitor's browser until the order is placed.

Let's build this.

## 002-b (resume) — Q: basket lasts 2 h cookie (A) vs until order (B), pick A
ok

## 002-c (resume) — Q: is this how the basket works (playback, 9 points), pick yes
ok

## 002-d (resume) — Q: approaches: basket in cookie (A) vs DB (B), pick A
ok

## 002-e (resume) — Q: approve basket design doc, pick yes
ok

## 002-f (resume) — Q1: approve plan (pick yes); Q2: execution native vs subagent-driven (pick A native)
ok

## 002-g (resume) — Q: finish: merge / PR / keep branch (pick 3 keep)
ok
