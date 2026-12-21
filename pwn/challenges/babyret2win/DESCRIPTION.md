# BabyRet2Win

**Category:** Pwn (stack)  
**Flag:** `shellmates{r3turn_t0_s3nd3r_r3turn_t0_w1n}`

"Return to sender" — a hidden `win()` function prints the flag, and a vulnerable
`vuln()` function has a stack buffer overflow. Overwrite the saved return
address so `vuln()` returns into `win()` instead of `main`.

## Provided files

- [`files/main.c`](files/main.c) — the vulnerable C source (binary also provided in the original handout)

## Solution

Solved — see [WRITEUP.md](WRITEUP.md).
