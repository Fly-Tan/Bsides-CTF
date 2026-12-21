#!/usr/bin/env python3
import socket, re, random, time, sys
from fpylll import IntegerMatrix, LLL
from flint import fmpz_poly
from Crypto.Util.number import long_to_bytes

HOST = 'crypto-boneh-appetit.challenges.bsides.shellmates.club'
PORT = 11101
M_SAMPLES = 32

def polymul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return r

def coppersmith(f, N, X, m=4, t=1):
    d = len(f) - 1
    fpows = [[1]]
    for _ in range(m):
        fpows.append(polymul(fpows[-1], f))
    polys = []
    for i in range(m):
        Ni = pow(N, m - i)
        for j in range(d):
            polys.append([0] * j + [Ni * c for c in fpows[i]])
    for j in range(t):
        polys.append([0] * j + fpows[m])
    D = max(len(p) for p in polys)
    dim = len(polys)
    M = IntegerMatrix(dim, D)
    for r, p in enumerate(polys):
        for c, coef in enumerate(p):
            M[r, c] = coef * pow(X, c)
    LLL.reduction(M)
    sols = set()
    for r in range(dim):
        row = [M[r, c] for c in range(D)]
        coeffs = []
        xp = 1
        ok = True
        for val in row:
            if val % xp != 0:
                ok = False
                break
            coeffs.append(val // xp)
            xp *= X
        if not ok:
            continue
        while coeffs and coeffs[-1] == 0:
            coeffs.pop()
        if len(coeffs) <= 1:
            continue
        try:
            roots = fmpz_poly(coeffs).roots()
        except Exception:
            continue
        for rt, mult in roots:
            cand = int(rt)
            if 0 < cand < X and sum(c * pow(cand, i, N) for i, c in enumerate(f)) % N == 0:
                sols.add(cand)
    return sols

def solve_hnp(N, alphas, tickets):
    m = len(alphas)
    u = [round(t * N) for t in tickets]
    E = N // (1 << 52)
    S = 1 << 54
    d = m + 2
    M = IntegerMatrix(d, d)
    for i in range(m):
        M[i, i] = N * S
    for i in range(m):
        M[m, i] = alphas[i] * S
    M[m, m] = 1
    for i in range(m):
        M[m + 1, i] = u[i] * S
    M[m + 1, m + 1] = N
    LLL.reduction(M)
    for r in range(d):
        val = abs(M[r, m]) % N
        for cand in {val, (N - val) % N}:
            if cand == 0:
                continue
            good = True
            for i in range(m):
                t = alphas[i] * cand % N
                e = abs(t - u[i])
                e = min(e, N - e)
                if e > 8 * E + 16:
                    good = False
                    break
            if good:
                return cand
    return None

class Conn:
    def __init__(self):
        self.s = socket.create_connection((HOST, PORT), timeout=15)
        self.s.settimeout(10)
        self.buf = b''
    def recvuntil(self, tok):
        while tok not in self.buf:
            chunk = self.s.recv(8192)
            if not chunk:
                break
            self.buf += chunk
        i = self.buf.find(tok) + len(tok)
        out = self.buf[:i]
        self.buf = self.buf[i:]
        return out
    def send(self, b):
        self.s.sendall(b)

def main():
    c = Conn()
    head = c.recvuntil(b'your public key > ').decode(errors='replace')
    N = int(re.search(r'N = (\d+)', head).group(1))
    g = int(re.search(r'g = (\d+)', head).group(1))
    A = int(re.search(r'A = (\d+)', head).group(1))
    f = [int(x) for x in re.search(r'f = \[([^\]]+)\]', head).group(1).split(',')]
    print(f'[+] N bits={N.bit_length()}, g={g}, f={f}', file=sys.stderr)
    alphas = []
    tickets = []
    for i in range(M_SAMPLES):
        while True:
            r = random.randrange(1, N)
            X = pow(g, r, N)
            if 1 < X < N - 1:
                break
        alpha = pow(A, r, N)
        c.send(f'{X}\n'.encode())
        resp = c.recvuntil(b'your public key > ' if i < M_SAMPLES - 1 else b'\n').decode(errors='replace')
        # If last response includes prompt-less line; recvuntil(b'\n') might stop at prompt? handle robustly
        if i == M_SAMPLES - 1 and 'ticket =' not in resp:
            # read more
            while 'ticket =' not in resp:
                ch = c.s.recv(8192)
                if not ch: break
                resp += ch.decode(errors='replace')
        mt = re.search(r'ticket = ([0-9.eE+-]+)', resp)
        if not mt:
            # try reading raw more from socket
            data = resp.encode(errors='replace')
            while b'ticket =' not in data:
                ch = c.s.recv(8192)
                if not ch: break
                data += ch
            mt = re.search(r'ticket = ([0-9.eE+-]+)', data.decode(errors='replace'))
        ticket = float(mt.group(1))
        alphas.append(alpha)
        tickets.append(ticket)
    c.s.close()
    print('[+] collected 32 tickets', file=sys.stderr)
    lucky = solve_hnp(N, alphas, tickets)
    print(f'[+] lucky recovered: {lucky is not None}', file=sys.stderr)
    assert lucky is not None
    # f(m) - lucky = 0 mod N, monic degree 3
    cinv = pow(f[3], -1, N)
    poly = [(f[0] - lucky) * cinv % N, f[1] * cinv % N, f[2] * cinv % N, 1]
    X_bound = 1 << (8 * 36)
    roots = coppersmith(poly, N, X_bound, m=4, t=1)
    for rt in roots:
        b = long_to_bytes(rt)
        if b.startswith(b'shellmates{') and b.endswith(b'}'):
            print(b.decode())
            return
    print('[!] roots:', roots, file=sys.stderr)
    for rt in roots:
        print(long_to_bytes(rt))

if __name__ == '__main__':
    main()
