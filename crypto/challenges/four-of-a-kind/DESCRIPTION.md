# Four Of A Kind

**Category:** Crypto (hash / birthday attack)  
**Flag:** `shellmates{th3_4byss_g4z3s_b4ck}`

Find four different inputs whose 64-bit truncated SHA-256 hashes XOR to zero:

```python
salt = os.urandom(8)
H = lambda x: int.from_bytes(sha256(salt + x).digest()[:8], "big")
# need 4 distinct x with H(x1)^H(x2)^H(x3)^H(x4) == 0
```

This is a birthday attack on a 22-bit condition, solved with sorting and a
meet-in-the-middle trick.

## Provided files

- [`files/server.py`](files/server.py) — the challenge server

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/kind_exploit.py`](solution/kind_exploit.py).
