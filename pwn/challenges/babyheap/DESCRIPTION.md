# BabyHeap

**Category:** Pwn (heap)  
**Flag:** `shellmates{h34p_chunks_l1v3_n3xt_d00r_t00}`

"Heap chunks live next door" — two allocations sit side by side. Overflowing
the first (`user[16]`) lets you rewrite the second one's contents, reaching a
`win()` function that prints the flag.

## Provided files

- [`files/main.c`](files/main.c) — the vulnerable C source

## Solution

Solved — see [WRITEUP.md](WRITEUP.md).
