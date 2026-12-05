---
depends_on: [001-store-catalog]
source: ["IDEA.md#what-we-want"]
---
# 006 Back office sign in

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- The back office changes prices and shows customer addresses.
- A stranger in it can change the store or read personal data.
- The back office teas (007) and orders (008) need it first.

## What

- The back office asks for a sign-in.
- The two owners get in, and nobody else does.

## Not this

- No customer accounts: the store has none.
- No teas or orders here: 007 and 008.
- No roles: both owners can do the same things.

## From your idea

- A back office for us ← IDEA.md#L15
- We are two people ← IDEA.md#L15
- Only the two of us can get in ← IDEA.md#L17

## Open questions

- 🟧 medium · How do the two owners sign in? Pick: an email and a password each, set up once on the machine, because it needs no outside service.
- 🟨 small · How does an owner get back in after a lost password? Pick: a command on the machine, because two people need no reset email.
- 🟨 small · Can a third person be added? Pick: no screen for it, because the text says only the two of you.
