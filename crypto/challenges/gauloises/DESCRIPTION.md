# Gauloises

| Field | Value |
|---|---|
| Category | Crypto |
| Points | 50 |
| Solves | 8 (100% liked) |
| Author | krypt00 |
| Service | `nc crypto-gauloises.challenges.bsides.shellmates.club 11104` |

> **Description:** Izouss would have loved this challenge

## What the challenge gives you

A ZIP (`dist.zip`) containing:

- `server.py` — the Python program that runs behind the `nc` service
- `flag.txt` — a **fake** flag used only for local testing
- `Dockerfile` — Python 3.12 + `pycryptodome`, runs the server through `socat`
- `docker-compose.yml` — maps the service to port 1732 inside Docker

## What the service does

On each connection the server:

1. generates two random 512-bit primes `p` and `q` such that `p-1` and `q-1` are
   not divisible by `e = 17`;
2. computes `n = p*q`, `dp = 17^-1 mod (p-1)`, `dq = 17^-1 mod (q-1)`;
3. cuts `p`, `q`, `dp`, `dq` into sixteen 32-bit chunks;
4. prints `n`, `e`, and a 16-element list `w` where
   `w[i] = (P[i] ^ (DP[i] >> 3)) + ((Q[i] ^ DQ[i]) << 8) + (P[i] & Q[i])`;
5. asks you for `p` and `q`; you have 5 seconds to answer, then you get the flag.

## Goal

Recover `p` and `q` from `n`, `e` and `w`, and submit them to the service.

Flag: `shellmates{4f02cb4cdb34fdd82694cc260a153fcc}`
