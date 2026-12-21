# FauxPassport

**Category:** Pwn (heap)  
**Flag:** `shellmates{0ff_by_0n3_s1gn4tur3_f0rg3d_th3_st4mp}`

A heap challenge with a menu (sign/show passport, declare/drop bag, cross
border). It combines a **fastbin dup** (double-free, because `free` doesn't null
the pointer) with an **off-by-one** in `passport.name[8]`, forging a fake chunk
that overlaps the global `passport` structure. Set `passport.cleared = 0x1337`
to cross the border and get the flag.

## Provided files

- [`files/main.c`](files/main.c) — the vulnerable C source

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/faux_remote.py`](solution/faux_remote.py).
