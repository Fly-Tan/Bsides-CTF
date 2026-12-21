# Space Miner

**Category:** Reverse / Web  
**Flag:** `shellmates{m1n3_1000_1s_just_4_sugg3st10n}`

Only a stripped PIE binary is given (no service address in the handout).
Reversing it (starting with `strings`) reveals a hidden HTTP API. Talk to that
API directly and claim the flag for "mining 1000" — without ever playing.

## Provided files

- [`files/spaceminer`](files/spaceminer) — the challenge binary

## Solution

Solved — see [WRITEUP.md](WRITEUP.md).

> Reference: https://marouanemess.github.io/ctf-writeups/categories/rev.html
