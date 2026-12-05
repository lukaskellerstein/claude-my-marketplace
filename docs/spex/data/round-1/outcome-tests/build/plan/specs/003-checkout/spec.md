---
depends_on: [002-basket]
source: ["IDEA.md#what-we-want", "IDEA.md#what-we-do-not-know"]
---
# 003 Checkout

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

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
- 🟧 medium · Which country? Settles: you (see 001). The address check needs it.
- 🟨 small · Which fields make the address? Pick: street, city and postal code, with the country fixed.
- 🟨 small · Is the email address checked? Pick: only its form, because the confirmation (005) shows if it arrives.
