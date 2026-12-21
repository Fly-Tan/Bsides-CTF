# Camel

**Category:** Crypto  
**Points:** 475  
**Author:** y8w3ly

> s3iba lkhobza ah  
>  
> author: y8w3ly

## Provided files

- [`files/chall.py`](files/chall.py) — the generator
- [`files/output.txt`](files/output.txt) — 15 large numbers

```python
from Crypto.Util.number import bytes_to_long, getPrime
flag = b"shellmates{REDACTED}"
a = bytes_to_long(flag)
for _ in range(15):
    b = getPrime(256)
    c = getPrime(128)
    print(a*b + c)
```

The flag is `a`; each printed number is `a*b + small_noise`. Recover `a`.

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/solve.py`](solution/solve.py)
(LLL lattice attack).
