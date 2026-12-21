# Zucker

**Category:** Crypto (Coppersmith)  
**Flag:** `shellmates{h1dd3n_h4rm0ny_b34ts_th3_0bv10us}`

RSA with `e = 3`. The message is the flag shifted left by 64 bits, with 8 random
bytes (64 bits) appended as padding:

```
c = pow((m << 64) | random_64_bits, 3, n)
```

Because the padding is small relative to the modulus, a Coppersmith small-root
attack recovers it from a single ciphertext.

## Provided files

- [`files/chall.py`](files/chall.py) — the generator
- [`files/output.txt`](files/output.txt) — the ciphertext(s)

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/zucker_solve.py`](solution/zucker_solve.py).
