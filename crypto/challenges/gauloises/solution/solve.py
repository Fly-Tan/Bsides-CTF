#!/usr/bin/env python3
"""
Gauloises — automated solver.

Connects to crypto-gauloises.challenges.bsides.shellmates.club:11104,
reads n, e and w, recovers p and q bit by bit, sends them and prints the flag.

Only the Python standard library is needed.
"""

import ast
import socket
import sys
import time

HOST = "crypto-gauloises.challenges.bsides.shellmates.club"
PORT = 11104
BITS = 512          # p and q are 512-bit primes
CHUNK = 32          # the leak w uses 32-bit chunks
NCHUNK = BITS // CHUNK


def recover_factors(n, e, w, timeout=10):
    """Return (p, q, k, l) for the given challenge instance."""
    n_bits = [(n >> i) & 1 for i in range(2 * BITS)]

    # k and l are the small multipliers in e*dp = 1 + k*(p-1), etc.
    # They are between 1 and e-1, so we just try all of them.
    for k in range(1, e):
        for l in range(1, e):
            result = _search(n, n_bits, e, w, k, l, timeout)
            if result:
                return result + (k, l)
    return None


def _search(n, n_bits, e, w, k, l, timeout):
    """
    Depth-first search over the bits of p and q, from the least
    significant bit upwards.  At every bit we keep four running carries:

      cp   - carry of the multiplication p*q
      cdp  - carry of the addition dp + (dp<<4)   (because e = 17)
      cdq  - carry of the addition dq + (dq<<4)
      cw   - carry of the leaked w equation

    Wrong guesses are thrown away immediately, so only a handful of
    branches survive each bit.
    """
    start = time.time()
    nodes = 0
    # state: bit_index, p_prefix, q_prefix, dp_prefix, dq_prefix,
    #        cp, cdp, cdq, cw
    stack = [(0, 0, 0, 0, 0, 0, 0, 0, 0)]

    while stack:
        t, p, q, dp, dq, cp, cdp, cdq, cw = stack.pop()
        nodes += 1
        if nodes % 200000 == 0 and time.time() - start > timeout:
            return None

        if t == BITS:
            # Final exact checks (the bit recursion is necessary but we
            # also make sure the full integers really match).
            if e * dp == 1 + k * (p - 1) and e * dq == 1 + l * (q - 1) and p * q == n:
                return p, q
            continue

        i, s = divmod(t, CHUNK)
        for pb in ([1] if t == 0 else [0, 1]):      # p is odd
            np_ = p | (pb << t)
            for qb in ([1] if t == 0 else [0, 1]):  # q is odd
                nq = q | (qb << t)

                # --- dp bit from e*dp = k*p - (k-1) ---
                # e = 17 = 1 + 16, so bit t of e*dp is
                # dp_t + dp_{t-4} + carry.
                A = ((k * np_ - (k - 1)) >> t) & 1
                prev = (dp >> (t - 4)) & 1 if t >= 4 else 0
                dp_candidates = []
                for db in (0, 1):
                    total = db + prev + cdp
                    if (total - A) % 2 == 0:
                        nc = (total - A) // 2
                        if 0 <= nc <= 1:
                            dp_candidates.append((db, nc))
                if not dp_candidates:
                    continue

                # --- dq bit from e*dq = l*q - (l-1) ---
                Aq = ((l * nq - (l - 1)) >> t) & 1
                prevq = (dq >> (t - 4)) & 1 if t >= 4 else 0
                dq_candidates = []
                for db in (0, 1):
                    total = db + prevq + cdq
                    if (total - Aq) % 2 == 0:
                        nc = (total - Aq) // 2
                        if 0 <= nc <= 1:
                            dq_candidates.append((db, nc))
                if not dq_candidates:
                    continue

                # --- multiplication p*q = n ---
                prod = sum(((np_ >> j) & 1) * ((nq >> (t - j)) & 1)
                           for j in range(t + 1)) + cp
                if (prod - n_bits[t]) % 2 != 0:
                    continue
                cp2 = (prod - n_bits[t]) // 2
                if cp2 < 0:
                    continue

                # --- leaked w equation ---
                if s >= 3:
                    b = s - 3   # w bit b becomes known once dp bit b+3 is known
                    x = ((np_ >> (CHUNK * i + b)) & 1) ^ dp_candidates[0][0]
                    gb = CHUNK * i + b - 8
                    y = (((nq >> gb) & 1) ^ ((dq >> gb) & 1)) if b >= 8 else 0
                    z = ((np_ >> (CHUNK * i + b)) & 1) & ((nq >> (CHUNK * i + b)) & 1)
                    total_w = x + y + z + cw
                    if (total_w & 1) != ((w[i] >> b) & 1):
                        continue
                    cw2 = total_w >> 1
                else:
                    cw2 = cw

                # Finish the high bits (29..40) of this chunk of w.
                if s == CHUNK - 1:
                    cwx = cw2
                    ok = True
                    for b in range(29, 41):
                        x = (np_ >> (CHUNK * i + b)) & 1 if b < CHUNK else 0
                        z = x & ((nq >> (CHUNK * i + b)) & 1) if b < CHUNK else 0
                        gb = CHUNK * i + b - 8
                        if b - 8 < CHUNK:
                            dqb = dq_candidates[0][0] if gb == t else ((dq >> gb) & 1)
                            y = ((nq >> gb) & 1) ^ dqb
                        else:
                            y = 0
                        total_w = x + y + z + cwx
                        if (total_w & 1) != ((w[i] >> b) & 1):
                            ok = False
                            break
                        cwx = total_w >> 1
                    if not ok or cwx != 0:
                        continue
                    cw2 = 0

                for dbp, cdp2 in dp_candidates:
                    ndp = dp | (dbp << t)
                    for dbq, cdq2 in dq_candidates:
                        ndq = dq | (dbq << t)
                        stack.append((t + 1, np_, nq, ndp, ndq,
                                      cp2, cdp2, cdq2, cw2))
    return None


def main():
    sock = socket.create_connection((HOST, PORT), timeout=10)
    sock.settimeout(10)
    buf = b""
    while b"p = " not in buf:
        chunk = sock.recv(65536)
        if not chunk:
            break
        buf += chunk
    lines = buf.decode(errors="replace").splitlines()
    data = {}
    for line in lines:
        if "=" in line:
            key, val = line.split("=", 1)
            key = key.strip()
            if key in ("n", "e", "w"):
                data[key] = ast.literal_eval(val.strip())

    print(f"Received n ({data['n'].bit_length()} bits), e = {data['e']}, "
          f"w = {len(data['w'])} chunks", flush=True)

    result = recover_factors(data["n"], data["e"], data["w"])
    if not result:
        print("Could not recover factors", file=sys.stderr)
        sys.exit(1)
    p, q, k, l = result
    print(f"Recovered p and q (k={k}, l={l}); sending them", flush=True)

    sock.sendall(str(p).encode() + b"\n" + str(q).encode() + b"\n")
    sock.settimeout(10)
    out = b""
    try:
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            out += chunk
    except socket.timeout:
        pass
    print(out.decode(errors="replace"))


if __name__ == "__main__":
    main()
