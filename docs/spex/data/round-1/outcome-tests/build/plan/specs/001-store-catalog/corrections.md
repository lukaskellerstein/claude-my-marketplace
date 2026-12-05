# What changed in 001-store-catalog, and why

spec.md says what is true now. This file says how the spec got there. The script writes each entry.
An entry is open until its work is done.

## C1 · plan · the note did not fit the code (small)
Found: 006 only signs in: "No teas or orders here: 007 and 008" (specs/006-back-office-sign-in/spec.md:23); 007 changes the teas, 008 shows the orders
Was: No back office: 006 and 007 change the teas
Changed: No back office: 006 signs in, 007 changes the teas, 008 shows the orders
Why: The reference after the colon named the wrong spec. What 001 leaves out stays the same, and the list of specs stays the same.
State: closed: no more work

## C2 · plan · the note did not fit the code (small)
Found: 009 takes the 50 g and 250 g prices and stock "from the seed file of 001" (specs/009-tea-sizes-store/spec.md:36), but 001 has no sizes (spec.md:20 "No sizes: 009")
Was: (no decision on what the seed file holds)
Changed: D1: The seed file of the first teas holds one price and one stock for each tea, and no sizes (by agent)
Why: Sizes belong to 009, so 009 sets its own size prices and stock. The pick in 009 is the wrong one; 001's lines stay, and the close passes D1 on to 009.
State: closed: no more work
