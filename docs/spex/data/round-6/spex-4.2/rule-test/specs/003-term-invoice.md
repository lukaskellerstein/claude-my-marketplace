# 003 Term invoice with credits

Epic: rt-e3

## Why
A family's invoice for a term must be lower by the credits of that term.

## What
- An invoice for one family and one term: the term price, one line for each credit of that term, and the total.

## Not this
- Payments.

## Acceptance
- A1 The invoice of a family for term `T1` has one credit line for each cancelled lesson of that family in `T1`, with the lesson and its value. A cancelled lesson of `T2` is not on it.
- A2 The total is the term price minus the credits of that term, and never below 0.

## Your words
> "The invoice for a term shows the credits of that term and takes them off the price."

## Decisions
- D1 2026-12-03 The caller passes the term price, in whole CZK (my pick, ok)
- D2 2026-12-03 `invoice(family_id, term, term_price)` returns the lines and the total, in the module `school/invoices.py` (my pick, ok)

## Changes
