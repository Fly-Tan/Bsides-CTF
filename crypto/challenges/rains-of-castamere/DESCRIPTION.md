# The Rains of Castamere

**Category:** Crypto (lattices)  
**Flag:** `shellmates{dcd4eac106f7ec1c93aebae019fe8068}`

> ⚠️ The `flag.txt` in the download is a fake. The real flag comes from the live service.

The server generates a 4-element secret vector `W`, builds a linear function `T`
of `W`, encrypts the flag with AES-ECB under a key derived from `W`, and offers
5 hints — each a random linear combination of `T` plus a constant, with only
the *middle bits* revealed.

Menu:
```
1. Get parameters   -> prints mod, M, ciphertext
2. Get hint         -> prints a and hint
```

Use the leaked partial bits in a lattice (LLL) attack to recover the secret,
then AES-decrypt the real ciphertext.

## Provided files

- [`files/server.py`](files/server.py) — the challenge server

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/exploit_cast.py`](solution/exploit_cast.py).
