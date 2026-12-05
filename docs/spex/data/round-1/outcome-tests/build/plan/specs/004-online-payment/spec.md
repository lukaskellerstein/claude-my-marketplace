---
depends_on: [003-checkout]
source: ["IDEA.md#what-we-want", "IDEA.md#what-we-do-not-know"]
---
# 004 Online payment

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- The customer pays when they order, so the owners ship only what is paid.
- You do not know how online payment works.
- The confirmation email (005) and the back office orders (008) need to know an order is paid.

## What

- At the end of the checkout, the visitor pays for the order online.
- The order counts as paid only when the payment goes through.

## Not this

- No real money: this is a test project, and the store runs on the developer machine (you, 2026-12-01).
- No refunds: your text does not ask for them.
- No payment by bank transfer or on delivery: the text says "pay online".

## From your idea

- pay online ← IDEA.md#L11
- We do not know how online payment works ← IDEA.md#L25-L26
- Whatever you build, two people must be able to run it ← IDEA.md#L26-L27

## Open questions

- 🟥 big · Which payment provider? You do not know how online payment works. Pick: a provider with a free test mode and a hosted payment page (Stripe Checkout, for example), because the card data never touches the store, two people can run its account from a web page (L26-L27), and a test project needs no live account. Settles: plan, with a researcher.
- 🟧 medium · Real payments, or the provider's test mode only? Pick: test mode only, because you said this is a test project on the developer machine.
- 🟧 medium · Who opens the provider's test account, and where do its keys go? Settles: you, after plan picks the provider. The keys stay out of git.
- 🟧 medium · What happens when a payment fails, or the visitor cancels? Pick: the order stays unpaid, and the visitor goes back to the basket with its teas.
- 🟧 medium · Does a paid order lower the stock? Pick: yes, at payment, so the store never shows stock that is sold.
