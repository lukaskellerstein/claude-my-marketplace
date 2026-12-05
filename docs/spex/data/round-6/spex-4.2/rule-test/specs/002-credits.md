# 002 Credits for cancelled lessons

Epic: rt-e2

## Why
A family paid for a lesson that did not take place. It gets the value back as a credit.

## What
- Each cancelled lesson gives its family one credit of the lesson's value.
- Other parts of the program can ask for the list of a family's credits.

## Not this
- How a credit lowers an invoice: spec 003.

## Acceptance
- A1 After a lesson of 450 CZK is cancelled, the credit list of its family has one credit of 450 CZK for that lesson.
- A2 The same event handled twice gives one credit.
- A3 A family with no cancelled lesson has an empty credit list.

## Your words
> "If we cancel a lesson, the family gets the money for it back as a credit."

## Decisions
- D1 2026-12-03 Credits are kept in memory, in the module `school/credits.py` (my pick, ok)

## Changes
