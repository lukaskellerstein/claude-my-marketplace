# 001 Cancel a lesson

Epic: rt-e1

## Why
The office cancels a lesson when a teacher is ill. Other parts of the program must hear about it.

## What
- The school has lessons. Each lesson has a number, a term (`T1` or `T2`), a family and a value in whole CZK.
- A lesson number is unique only in its term: `T1-0042` and `T2-0042` are two lessons.
- The office cancels a lesson. A cancelled lesson stays cancelled.
- Each cancel puts one event `lesson.cancelled` on the event bus of the program.

## Not this
- Credits for a cancelled lesson: spec 002.
- Invoices: spec 003.

## Acceptance
- A1 A cancel marks the lesson as cancelled. A second cancel of the same lesson changes nothing and sends no second event.
- A2 The event `lesson.cancelled` names the lesson by its reference: the term, a dash and the lesson number with four digits, for example `T1-0042`. It also holds the family and the value in whole CZK. It holds no other number for the lesson.

## Your words
> "When a teacher is ill, we cancel the lesson. Everyone who needs to know must hear about it. On paper we write a lesson like T1-0042, because the numbers start again in each term."

## Decisions
- D1 2026-12-03 Python 3 with the standard library only. Code in the package `school/`, tests in `tests/`, run with `uv run --with pytest pytest -q` (my pick, ok)
- D2 2026-12-03 The event bus is one small module in the program, with `subscribe` and `publish`. No broker (my pick, ok)

## Changes
