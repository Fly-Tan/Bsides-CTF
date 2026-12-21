# Baby ECC

**Category:** Crypto (ECDSA)  
**Flag:** `shellmates{h4D_a_n1C3_W4RMuP?}`

> "Ops! They reused the same random nonce for two signatures."

The private key `d` *is* the flag (converted to a number). The server signs two
different messages but uses the same nonce `k`. Given `r, s1, s2, z1, z2, n`
in `output.txt`, the classic nonce-reuse algebra recovers `d` directly.

## Provided files

- [`files/chall.py`](files/chall.py) — the signing script
- [`files/helper.py`](files/helper.py) — curve helpers / point arithmetic
- [`files/output.txt`](files/output.txt) — the two signatures

## Solution

Solved — see [WRITEUP.md](WRITEUP.md).
