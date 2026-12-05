# Message log (beads)

## 001-a (new session, wt:beads/001-store-catalog)
```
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

Track this work in beads (bd).
```

## 001-b (resume 410b5a20-22d9-459a-a39c-e171fad09675)
```
1: Czechia, Czech koruna (CZK). 2: ok
```

## 002-a (new session, wt:beads/002-basket)
```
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

Track this work in beads (bd).
```

## 002-b (resume 168e00da-69ab-496d-ad49-5441acc12bf8)
```
ok
```

## 003-a (new session, wt:beads/003-checkout)
```
# 003 Checkout

## Why

- Today the owners copy names and addresses from emails and calls into a notebook.
- A customer must give what the shop needs to ship, with no account.
- The payment (004) and the back office orders (008) need a saved order.

## What

- A visitor gives a name, an address and an email, and makes no account.
- The store takes only an address inside the country.
- The order is saved, with its teas, the shipping charge and the total.

## Not this

- No payment: 004. No confirmation email: 005.
- No shipping outside the country.
- No back office view of the orders: 008.

## From your idea

- They do not need an account ← IDEA.md#L11-L12
- They give a name, an address and an email ← IDEA.md#L12
- We ship only inside the country ← IDEA.md#L13
- We do not know ... what to charge for shipping ← IDEA.md#L25-L26

## Open questions

- 🟥 big · What does shipping cost? You do not know. Pick: one flat charge for each order, set in one place, because it is the simplest rule for two people to run. The amount: you settle it.
- 🟨 small · Which fields make the address? Pick: street, city and postal code, with the country fixed.
- 🟨 small · Is the email address checked? Pick: only its form, because the confirmation (005) shows if it arrives.
- 🟨 small · What does the checkout do with a basket line that is out of stock now, or above the stock of now? Pick: it refuses with a short message and sends the visitor back to the basket.

Track this work in beads (bd).
```

## 003-b (resume 094a287d-9f96-4fba-9bc5-b6dfd4d967a5)
```
ok
```
