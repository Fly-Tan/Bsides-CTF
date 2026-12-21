# 12 — Zucker (Crypto, Hard)

**Flag:** `shellmates{h1dd3n_h4rm0ny_b34ts_th3_0bv10us}`

> RSA with `e = 3`. The message is the flag shifted left by 64 bits, with 8 random bytes (64 bits) appended as padding. Because the padding is *small* relative to the modulus, a **Coppersmith small-root attack** recovers it from a single ciphertext.

---

## 1. The challenge

Source: `challenges/zucker_chall.py`:

```python
FLAG = os.environ.get("FLAG", "...").encode()
assert 44 <= len(FLAG) <= 46

m = bytes_to_long(FLAG)
for _ in range(2):
    n = cup()                                   # RSA modulus, gcd(3, p-1)=gcd(3, q-1)=1
    c = pow((m << 64) | bytes_to_long(os.urandom(8)), 3, n)
    print(f"{n = }\nc = {c}")
```

So the plaintext is:

```
M = (flag_as_integer << 64) + random_64_bit_padding
```

We know the flag's prefix (`shellmates{`) and its length (44–46 bytes). We do **not** know the middle of the flag or the 64-bit padding. Two ciphertexts with different moduli/padding are given.

## 2. The idea (explain it like a kid)

With `e = 3`, the ciphertext is `c = M³ mod n`. If `M` were small enough that `M³ < n`, we could just take a normal cube root. But `M` is ~350 bits and `n` is ~1024 bits, so `M³` (~1050 bits) wraps around `n` — the cube root is lost.

However, we know most of `M` already:

```
M = A + x
```

- `A` = the flag prefix shifted into place (known high part),
- `x` = the unknown part (rest of flag + 64-bit padding), which is **small** (< 2^329 for a 44-byte flag).

Coppersmith's method finds small roots `x` of a polynomial modulo `n`:

```
f(x) = (A + x)³ − c   (mod n)
```

If `|x| < n^(1/3)` (roughly), LLL can find it. Here `x` is ~329 bits while `n^(1/3)` ~341 bits, so it is just within reach — hence the need for a tuned lattice (large `m`, small `t`).

## 3. Building the polynomial

With `A = P << (8·(L−11) + 64)` where `P = bytes_to_long(b'shellmates{')` and `L` = flag length:

```
f(x) = (A + x)³ − c  mod n
     = [A³−c] + [3A²]x + [3A]x² + x³
```

So the coefficient list is:

```python
f = [(A**3 - c) % n, (3*A*A) % n, (3*A) % n, 1]
X = 1 << (8*L - 24)     # bound on x (unknown bytes + 64-bit padding)
```

For `L=44`: `X = 2^328` (roughly), and `n^(1/3) ≈ 2^341`. Good.

## 4. The Coppersmith lattice (Howgrave-Graham)

We build many polynomials that all vanish at the true root `x0`, shift/scale them, put their coefficients into a matrix, and run **LLL**. The shortest vector gives a polynomial over the **integers** (not mod n) that has the same small root. We then find that root with `sympy`.

Key parameters that worked: **`m = 20, t = 0`**, giving a lattice of dimension 60. LLL took ~70 seconds. (Smaller `m` failed; this is a deliberately tight instance.)

## 5. Step-by-step solution

The full solver is `scripts/zucker_solve.py`. Simplified core:

```python
from fpylll import IntegerMatrix, LLL
import sympy

def poly_mul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            r[i+j] += x*y
    return r

def poly_pow(a,e):
    r=[1]
    for _ in range(e): r = poly_mul(r,a)
    return r

def coppersmith(f, n, X, m=20, t=0):
    d = len(f)-1
    polys = []
    for i in range(m):
        fi = poly_pow(f, i)
        nm = n**(m-i)
        for j in range(d):
            polys.append([0]*j + [c*nm for c in fi])
    fm = poly_pow(f, m)
    for i in range(t):
        polys.append([0]*i + fm[:])
    dim = len(polys)
    B = IntegerMatrix(dim, dim)
    for r, poly in enumerate(polys):
        for c, coef in enumerate(poly):
            B[r, c] = coef * (X**c)
    LLL.reduction(B)
    # turn shortest row into polynomial, find integer roots with sympy
    ...
```

Then:

```python
for L in [44, 45, 46]:
    A = P << (8*(L-11) + 64)
    X = 1 << (8*L - 24)
    f = [(A**3 - c1) % n1, (3*A*A) % n1, (3*A) % n1, 1]
    roots = coppersmith(f, n1, X, m=20, t=0)
    for x0 in roots:
        y = A + int(x0)
        if pow(y, 3, n1) == c1:
            flag = long_to_bytes(y >> 64)   # drop the 64-bit padding
            if flag.startswith(b'shellmates{'):
                print(flag)
```

Output: `shellmates{h1dd3n_h4rm0ny_b34ts_th3_0bv10us}`

## 6. Under the hood

- **Coppersmith's theorem**: you can find small roots of polynomials mod `n` if the root is smaller than roughly `n^(1/d)` for a degree-`d` polynomial. For `e=3`, the bound is `n^(1/3)`.
- **Howgrave-Graham** turns "root mod n" into "root over ℤ" by finding a short vector in a lattice of shifted polynomials. LLL does the short-vector finding.
- The appended 64-bit padding is what makes the naive cube root fail, but because it is *small*, it stays inside Coppersmith's bound — the "hidden harmony" the flag name hints at.
- Two ciphertexts are given as a backup / for verification; one is enough when the parameters are tuned.

## 7. Complete workflow

1. Read source; identify `e=3`, known prefix, unknown small suffix/padding.
2. Compute `A` (known high part) and `X` (bound on the unknown) for each candidate flag length.
3. Form `f(x) = (A+x)³ − c mod n`.
4. Build the Howgrave-Graham lattice, run LLL (`m=20, t=0`), extract integer roots with `sympy`.
5. Verify `pow(A+x0, 3, n) == c`, shift right 64 bits to drop padding, check flag format.
6. Use the second ciphertext to confirm if needed.

## 8. Lesson learned

- Low public exponent (`e=3`) is dangerous when plaintext is only *partially* unknown — always use proper padding (OAEP).
- Coppersmith + LLL recovers small unknowns even when they are hundreds of bits, as long as they fit the `n^(1/e)` bound.
- Lattice parameters (`m`, `t`) matter a lot; don't be afraid to increase `m` and accept a longer LLL run.
