#!/usr/bin/env python3
"""
Easy Gauloises (crypto, id 125) — solveur complet.

On dispose de n=p*q, e=65537, ct, et de 16 mots de 32 bits :
    a[i] = A[i] * B[i]            mod 2^32
    b[i] = A[i] + B[(i+3) % 16]   mod 2^32
    c[i] = A[(i+5) % 16] ^ B[i]
où A[i], B[i] sont les mots de 32 bits de p et q.

On reconstruit tous les bits des 32 mots (16 pour p, 16 pour q) du bit de poids
faible vers le bit de poids fort. Pour chaque position k, les équations de b, c
et a sont linéaires sur GF(2) si l'on connaît déjà les bits < k (les retenues
de l'addition et de la multiplication sont alors connues). On résout le système
linéaire, on énumère les quelques solutions (nullité faible), et on poursuit.
À la fin, p*q == n sélectionne l'unique paire (p,q) correcte.
"""
import re
from math import gcd

B = 1 << 32
MASK = B - 1


def solve_gf2(rows, nvars=32):
    """Résout un système linéaire sur GF(2).

    rows: liste de (mask, rhs) où mask encode les coefficients des nvars
    variables dans ses bits 0..nvars-1. Retourne (particuliere, base_noyau)
    ou None si le système est incompatible.
    """
    mat = [mask | (rhs << nvars) for mask, rhs in rows]
    pivots = {}  # col -> index de ligne
    r = 0
    for col in range(nvars):
        piv = None
        for i in range(r, len(mat)):
            if (mat[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        for i in range(len(mat)):
            if i != r and ((mat[i] >> col) & 1):
                mat[i] ^= mat[r]
        pivots[col] = r
        r += 1

    full_mask = (1 << nvars) - 1
    for i in range(r, len(mat)):
        if (mat[i] & full_mask) == 0 and ((mat[i] >> nvars) & 1):
            return None

    # solution particulière : variables libres = 0
    partic = 0
    for col, row in pivots.items():
        if (mat[row] >> nvars) & 1:
            partic |= 1 << col

    # base du noyau : une vector par variable libre
    free = [col for col in range(nvars) if col not in pivots]
    basis = []
    for f in free:
        vec = 1 << f
        for col, row in pivots.items():
            if (mat[row] >> f) & 1:
                vec |= 1 << col
        basis.append(vec)
    return partic, basis


def affine_solutions(partic, basis):
    sols = [partic]
    for vec in basis:
        sols = sols + [s ^ vec for s in sols]
    return sols


def solve_words(n, a, b, c, verbose=True):
    """Retrouve p et q à partir des mots a, b, c."""
    # Variables à chaque position de bit k :
    #   bit i       (0..15)  : A_i[k]
    #   bit 16+i    (0..15)  : B_i[k]
    states = [([0] * 16, [0] * 16)]  # (A_low, B_low) : bits < k déjà fixés

    for k in range(32):
        new_states = []
        for A_lo, B_lo in states:
            rows = []

            # c[i] = A[i+5] XOR B[i]  ->  A_{i+5}[k] XOR B_i[k] = c_i[k]
            for i in range(16):
                ai5 = (i + 5) % 16
                rows.append(((1 << ai5) | (1 << (16 + i)), (c[i] >> k) & 1))

            # b[i] = A[i] + B[i+3] mod 2^32
            # bit k : A_i[k] XOR B_{i+3}[k] XOR retenue = b_i[k]
            for i in range(16):
                j = (i + 3) % 16
                carry = ((A_lo[i] + B_lo[j]) >> k) & 1
                rows.append(((1 << i) | (1 << (16 + j)),
                             ((b[i] >> k) & 1) ^ carry))

            if k > 0:
                # a[i] = A_i * B_i mod 2^32.
                # Pour k>=1, le bit k du produit vaut
                #   (A_lo*B_lo >> k) + A_i[k]*(B_lo&1) + B_i[k]*(A_lo&1)  (mod 2)
                # C'est linéaire en A_i[k], B_i[k].
                for i in range(16):
                    carry = ((A_lo[i] * B_lo[i]) >> k) & 1
                    rhs = ((a[i] >> k) & 1) ^ carry
                    A0 = A_lo[i] & 1
                    B0 = B_lo[i] & 1
                    mask = 0
                    if B0:
                        mask |= 1 << i
                    if A0:
                        mask |= 1 << (16 + i)
                    rows.append((mask, rhs))

            sol = solve_gf2(rows)
            if sol is None:
                continue
            partic, basis = sol
            sols = affine_solutions(partic, basis)

            if k == 0:
                # bit 0 du produit : A_i[0] & B_i[0] = a_i[0] (non linéaire)
                for s in sols:
                    ok = True
                    for i in range(16):
                        abit = (s >> i) & 1
                        bbit = (s >> (16 + i)) & 1
                        if (abit & bbit) != (a[i] & 1):
                            ok = False
                            break
                    if not ok:
                        continue
                    An = [x | (((s >> i) & 1) << 0) for i, x in enumerate(A_lo)]
                    Bn = [x | (((s >> (16 + i)) & 1) << 0) for i, x in enumerate(B_lo)]
                    new_states.append((An, Bn))
            else:
                # en pratique la nullité est très faible (0 ou 1) grâce aux équations a
                for s in sols:
                    An = [x | (((s >> i) & 1) << k) for i, x in enumerate(A_lo)]
                    Bn = [x | (((s >> (16 + i)) & 1) << k) for i, x in enumerate(B_lo)]
                    new_states.append((An, Bn))

        states = new_states
        if verbose:
            print(f"  bit {k:2d} : {len(states)} état(s)")
        assert states, "aucun candidat"

    solutions = []
    for A, Bw in states:
        p = sum(A[i] << (32 * i) for i in range(16))
        q = sum(Bw[i] << (32 * i) for i in range(16))
        if p * q == n:
            solutions.append((p, q))
    return solutions


def main():
    txt = open('output.txt').read()
    n = int(re.search(r'n = (\d+)', txt).group(1))
    e = int(re.search(r'e = (\d+)', txt).group(1))
    ct = int(re.search(r'ct = (\d+)', txt).group(1))
    a = eval(re.search(r'a = (\[.*?\])', txt).group(1))
    b = eval(re.search(r'b = (\[.*?\])', txt).group(1))
    c = eval(re.search(r'c = (\[.*?\])', txt).group(1))

    # Sanity check des données
    assert len(a) == len(b) == len(c) == 16

    sols = solve_words(n, a, b, c)
    print(f"[+] {len(sols)} paire(s) (p,q) vérifiant p*q == n")
    assert len(sols) == 1
    p, q = sols[0]
    print("p =", p)
    print("q =", q)

    # Vérification complète des équations sur les mots
    A = [(p >> (32 * i)) & MASK for i in range(16)]
    B = [(q >> (32 * i)) & MASK for i in range(16)]
    assert [(A[i] * B[i]) & MASK for i in range(16)] == a
    assert [(A[i] + B[(i + 3) % 16]) & MASK for i in range(16)] == b
    assert [A[(i + 5) % 16] ^ B[i] for i in range(16)] == c
    assert p * q == n

    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    m = pow(ct, d, n)
    raw = m.to_bytes((m.bit_length() + 7) // 8, 'big')
    flag = raw.strip().decode()
    print("FLAG =", flag)
    assert pow(m, e, n) == ct
    assert flag.startswith("shellmates{") and flag.endswith("}")
    print("Vérifications: mots a,b,c, p*q==n, RSA -> OK")


if __name__ == '__main__':
    main()
