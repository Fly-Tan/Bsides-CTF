#!/usr/bin/env python3
"""Solveur pour Ad Infinitum (crypto, id 93)."""
import re, time
from decimal import Decimal, getcontext
from pathlib import Path

def solve(path='output.txt'):
    s = Path(path).read_text()
    A_s, B_s, C_s = re.findall(r'\d+', s)
    A, B, C = int(A_s), int(B_s), int(C_s)
    getcontext().prec = 1000
    V = (Decimal(A) + Decimal(B).sqrt()) / Decimal(C)  # V = k * x

    for k in range(2**19, 2**20):
        x = V / k
        if int(x) != ord('s'):
            continue
        y = x
        terms = []
        ok = True
        for _ in range(120):
            ai = int(y)
            if not (32 <= ai <= 126):
                ok = False
                break
            terms.append(ai)
            y = 1 / (y - ai)
        if not ok:
            continue
        # vérifie que la suite de termes est périodique (x est un irrationnel
        # quadratique purement périodique dont la période est le flag)
        for period in range(1, len(terms) // 2):
            if all(terms[i] == terms[i + period] for i in range(len(terms) - period)):
                flag = ''.join(chr(c) for c in terms[:period])
                if flag.startswith('shellmates{') and flag.endswith('}'):
                    return k, flag
    return None, None

if __name__ == '__main__':
    import sys
    t0 = time.time()
    path = sys.argv[1] if len(sys.argv) > 1 else 'output.txt'
    k, flag = solve(path)
    print(f'k = {k}')
    print(f'flag = {flag}')
    print(f'({time.time()-t0:.2f}s)')
