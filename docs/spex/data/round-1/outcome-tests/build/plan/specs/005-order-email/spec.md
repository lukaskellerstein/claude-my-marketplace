---
depends_on: [004-online-payment]
source: ["IDEA.md#what-we-want"]
---
# 005 Order email

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- A customer wants proof that the shop has the order.
- Today people order by email or by phone, and nothing confirms the order to them.
- With no account, the email is the customer's only record of the order.

## What

- After an order, the customer gets an email that confirms it.
- The email goes to the address the customer gave in the checkout (003).

## Not this

- No email to the owners: the back office (008) shows new orders.
- No "shipped" email: your text does not ask for it.
- No real email out to the internet: this is a test project on the developer machine (you, 2026-12-01).

## From your idea

- They give ... an email ← IDEA.md#L12
- and they get an email that confirms the order ← IDEA.md#L12-L13

## Open questions

- 🟧 medium · Is the email sent when the order is saved (003), or when it is paid (004)? Pick: when paid, so the email confirms an order that the shop ships.
- 🟧 medium · Where does the email go in this test project? Pick: a local mail catcher on the developer machine, because there is no real domain (you, 2026-12-01).
- 🟨 small · What does it say? Pick: the order number, the items, the shipping charge, the total and the address.
- 🟨 small · Which sender address? Settles: you. In the test project any address works.
