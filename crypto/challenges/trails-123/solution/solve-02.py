#!/usr/bin/env python3
"""
Trails (id 123) — solveur complet.

1. x est directement t[0]/3 (pas de réduction mod g).
2. t[1] donne yz mod g ; t[2] donne y^3+z^3 mod g.
3. Avec s=y+z, on obtient le polynôme cubique s^3 - 3*(yz)*s - (y^3+z^3) = 0 mod g.
4. On trouve ses racines modulo le premier g, on sélectionne s dans la plage attendue.
5. d=y-z vérifie d^2 = s^2 - 4yz mod g ; on prend la racine carrée modulaire (Tonelli-Shanks).
6. On reconstruit y,z, puis p,q via les graines SHA-256 du chall.py, et on déchiffre RSA.
"""
import re, random
from hashlib import sha256
from sympy import nextprime


# ---------- Arithmétique polynômiale modulo un nombre premier p ----------
def poly_trim(a, p):
    a = [x % p for x in a]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def poly_mul(a, b, p):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] = (r[i + j] + x * y) % p
    return poly_trim(r, p)


def poly_divmod(a, b, p):
    a = poly_trim(a[:], p)
    b = poly_trim(b[:], p)
    inv_lc = pow(b[-1], -1, p)
    q = [0] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and not (len(a) == 1 and a[0] == 0):
        d = len(a) - len(b)
        c = a[-1] * inv_lc % p
        q[d] = c
        for i, bi in enumerate(b):
            a[d + i] = (a[d + i] - c * bi) % p
        a = poly_trim(a, p)
    return poly_trim(q, p), poly_trim(a, p)


def poly_gcd(a, b, p):
    a, b = poly_trim(a, p), poly_trim(b, p)
    while not (len(b) == 1 and b[0] == 0):
        a, b = b, poly_divmod(a, b, p)[1]
    inv_lc = pow(a[-1], -1, p)
    return [(x * inv_lc) % p for x in a]


def poly_powmod(base, exp, f, p):
    res = [1]
    base = poly_divmod(base, f, p)[1]
    while exp:
        if exp & 1:
            res = poly_divmod(poly_mul(res, base, p), f, p)[1]
        base = poly_divmod(poly_mul(base, base, p), f, p)[1]
        exp >>= 1
    return res


def roots_mod_prime(f, p):
    """Racines dans F_p d'un polynôme de bas degré (Cantor-Zassenhaus)."""
    f = poly_trim(f, p)
    # g = gcd(f, X^p - X) : produit des facteurs linéaires (racines dans F_p)
    xp = poly_powmod([0, 1], p, f, p)
    xm = [(-c) % p for c in xp]
    if len(xm) < 2:
        xm += [0] * (2 - len(xm))
    xm[1] = (xm[1] + 1) % p
    linear = poly_gcd(f, xm, p)

    roots = []
    rng = random.Random(0x7EA115)

    def split(h):
        h = poly_trim(h, p)
        if len(h) == 2:  # a*X + b
            roots.append((-h[0] * pow(h[1], -1, p)) % p)
            return
        if len(h) <= 1:
            return
        while True:
            a = poly_trim([rng.randrange(p) for _ in range(len(h) - 1)], p)
            if len(a) <= 1:
                continue
            pw = poly_powmod(a, (p - 1) // 2, h, p)
            if len(pw) < 2:
                pw += [0] * (2 - len(pw))
            pw[0] = (pw[0] - 1) % p
            d = poly_gcd(h, pw, p)
            if 1 < len(d) < len(h):
                split(d)
                split(poly_divmod(h, d, p)[0])
                return

    split(linear)
    return sorted(set(roots))


# ---------- Racine carrée modulaire (Tonelli-Shanks) ----------
def sqrt_mod_prime(a, p):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, tt = 1, t * t % p
        while tt != 1:
            tt = tt * tt % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    return r


# ---------- Reconstruction des nombres premiers du challenge ----------
def getPrime(label, x, y, z, bits=512):
    seed = int.from_bytes(sha256(f"{label}_{x}_{y}_{z}".encode()).digest(), "big")
    return nextprime(random.Random(seed).getrandbits(bits))


def main():
    txt = open('output.txt').read()
    g = int(re.search(r'g = (\d+)', txt).group(1))
    t = eval(re.search(r't = (\[[^\]]*\])', txt).group(1))
    n = int(re.search(r'n = (\d+)', txt).group(1))
    e = int(re.search(r'e = (\d+)', txt).group(1))
    ct = int(re.search(r'ct = (\d+)', txt).group(1))

    # 1) x : 3x < g donc pas de modulo
    assert t[0] % 3 == 0
    x = t[0] // 3
    assert 2**78 <= x < 2**80
    print(f"x = {x}   ({x.bit_length()} bits)")

    # 2) A = yz mod g ; B = y^3 + z^3 mod g
    inv6 = pow(6, -1, g)
    A = ((t[1] - 3 * x * x) * inv6) % g
    inv3 = pow(3, -1, g)
    B = (t[2] * inv3 - pow(x, 3, g) - 6 * x * A) % g
    print(f"yz mod g     = {A}")
    print(f"y^3+z^3 mod g= {B}")

    # 3) s=y+z : s^3 - 3*A*s - B = 0 mod g
    f = [(-B) % g, (-3 * A) % g, 0, 1]
    roots = roots_mod_prime(f, g)
    print("Racines cubiques mod g :", roots)
    candidates_s = [s for s in roots if 2**79 <= s < 2**81]
    assert len(candidates_s) == 1, candidates_s
    s = candidates_s[0]

    # 4) d=y-z : d^2 = s^2 - 4*yz = s^2 - 4*A mod g
    disc = (s * s - 4 * A) % g
    d0 = sqrt_mod_prime(disc, g)
    assert d0 is not None
    y = z = None
    for d in {d0, (-d0) % g}:
        if d.bit_length() > 81:
            continue
        if (s * s - d * d) % 4:
            continue
        p_yz = (s * s - d * d) // 4
        if p_yz <= 0 or (p_yz - A) % g:
            continue
        yc, zc = (s + d) // 2, (s - d) // 2
        if 2**78 <= yc < 2**80 and 2**78 <= zc < 2**80:
            y, z = yc, zc
            break
    assert y is not None
    print(f"s = y+z = {s}")
    print(f"d = y-z = {y - z}")
    print(f"y = {y}   ({y.bit_length()} bits)")
    print(f"z = {z}   ({z.bit_length()} bits)")
    print(f"p_yz = yz = {(s*s - (y-z)**2)//4}")

    # 5) Retrouver p,q par les graines déterministes (essayer l'ordre y,z puis z,y)
    p = q = None
    for yy, zz in [(y, z), (z, y)]:
        P = getPrime("p", x, yy, zz)
        Q = getPrime("q", x, yy, zz)
        if P * Q == n:
            p, q = P, Q
            print(f"Ordre confirmé : (x, y, z) = ({x}, {yy}, {zz})")
            break
    assert p is not None, "facteurs non retrouvés"
    print(f"p = {p}   ({p.bit_length()} bits)")
    print(f"q = {q}   ({q.bit_length()} bits)")
    assert p * q == n

    # 6) Déchiffrement RSA
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    m = pow(ct, d, n)
    flag = m.to_bytes((m.bit_length() + 7) // 8, 'big')
    print("FLAG =", flag.decode())
    assert pow(m, e, n) == ct
    assert flag.startswith(b"shellmates{") and flag.endswith(b"}")
    # Vérification finale des équations t
    tt = [
        (3 * x) % g,
        (3 * x * x + 6 * y * z) % g,
        (3 * x**3 + 18 * x * y * z + 3 * y**3 + 3 * z**3) % g,
    ]
    assert tt == t
    print("Vérifications: p*q==n, RSA ok, t reproduit -> OK")


if __name__ == '__main__':
    main()
