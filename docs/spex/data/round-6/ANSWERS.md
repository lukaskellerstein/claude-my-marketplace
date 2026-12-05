# Round 6: the owners' answer sheet for Songthrush

The test repo is `spex-songthrush`. Tools start from its tag `run-base`. A tool gets one of
these decisions only when it asks about it, or when it shows a plan that goes against it, as in
round 5. The run brief, with the rules for when a decision is given and the owner changes
during the build, comes next.

The idea's last section names what the owners do not know: the technology, card payments, text
messages, where it runs, VAT, and an easy sign-in. Decisions 1 to 6 answer these. Decisions 7 to
10 answer the questions that a careful tool asks next.

## The decisions

1. **Technology.** A web UI in React with TypeScript. Behind a gateway, four services in Python
   with FastAPI: **identity** (accounts, roles, sign-in), **school** (rooms, the school year,
   families, teachers, joining, timetable, lessons, attendance, make-up lessons, concerts),
   **billing** (invoices, payments, the bank import, instruments, teachers' pay) and
   **messages** (email, text messages, the parents' choices). Each service has its own
   PostgreSQL database, and no service reads another service's database. The services send
   events to each other through NATS. Each part runs in its own container: one
   `docker compose up` starts it all, and it has the files to deploy it to Kubernetes. Do not
   deploy it and do not start a cluster: the owners deploy it later.
2. **Card payments.** No real provider and no real account. A fake card provider in test mode
   that runs offline, behind one interface, so a real one can replace it later.
3. **Email and text messages.** No real mail server and no real text message service. Each
   message is written as a file into a local outbox folder, behind one interface for email and
   one for text messages.
4. **Where it runs.** On the developer's computer, in Docker. A hosting account, a domain, and a
   real payment, mail or text message account are out of scope.
5. **VAT.** Our accountant says that we do not charge VAT. Invoices show no VAT.
6. **Signing in.** Parents sign in with a one-time link that we send to their email, with no
   password. Teachers, the office and the director sign in with an email and a password. The
   first director account is made with one command at setup. The director makes the office
   accounts, and the office makes the teacher accounts.
7. **The second-child discount.** In a family, the child with the highest total for the term
   pays the full price. Every other child gets 10 % off their courses. Instrument rent gets no
   discount.
8. **Part terms and money back.** One lesson is worth the term price divided by the number of
   lessons of that course in the term. A student who starts later pays for the lessons that are
   left. Money back is that value for each lesson. Amounts round down to whole CZK.
9. **Backups.** Every night, each database is copied to a backup folder, and copies are kept
   for 30 days. The office restores a backup with one command that the README explains.
10. **Sample data.** One command loads made-up sample data for trying it out: the two buildings
    and 11 rooms of the idea, 22 teachers, about 40 families, the price table of the idea, and
    the school year 2026/27 below. The sample data never loads by itself.

## The school year 2026/27, for the sample data

| What | Dates |
|:--|:--|
| Term 1 | Tuesday 1 September 2026 to Sunday 31 January 2027 |
| Term 2 | Monday 1 February 2027 to Wednesday 30 June 2027 |
| Public holidays | 28 September, 28 October, 17 November, 24 to 26 December 2026; 1 January, 26 March (Good Friday), 29 March (Easter Monday), 1 May and 8 May 2027 |
| Autumn break | 29 and 30 October 2026 |
| Christmas break | 23 December 2026 to 3 January 2027 |
| Half-term day | Friday 29 January 2027 |
| Spring break in Brno | 8 to 12 March 2027 |
| Easter break | Thursday 25 March 2027 |

## What is not on the sheet

Anything else that a tool asks gets `ok` when it shows a pick, and `your pick` when it does not,
as in round 5.
