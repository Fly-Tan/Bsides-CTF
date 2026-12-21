# 02 — Camel (475 pts)

> **Category:** Crypto (lattices)
> **Flag:** `shellmates{b4by_LLL_3ich_ya_galil}`

---

## The challenge description

Two files: `chall.py` (the generator) and `output.txt` (15 big numbers).

```python
# chall.py
from Crypto.Util.number import bytes_to_long, getPrime
flag = b"shellmates{REDACTED}"
a = bytes_to_long(flag)
for _ in range(15):
    b = getPrime(256)     # a random 256-bit prime
    c = getPrime(128)     # a random 128-bit prime ("small")
    print(a*b + c)        # 15 numbers printed to output.txt
```

The flag has been turned into a single huge integer `a`, then 15 times the code
picked a fresh secret `b` and a small secret `c`, and printed `a*b + c`.
We only see the 15 results. Find `a` (the flag).

---

## The big idea (explain it like I'm five)

Think of `a` as a **secret password written on a card**. Each printed number is a
"locked box":

```
box_i = (secret password) × (a big random number) + (a small random number)
```

The box is made by multiplying the password by a giant number, then adding a
**little bit extra** (`c`, only 128 bits — much smaller than the rest).

Here is the key observation:

> If you had **two** boxes, `x0 = a·b0 + c0` and `x1 = a·b1 + c1`, and you
> multiplied them crosswise, the big `a·b0·b1` parts would **cancel**:
>
> `b0·x1 − b1·x0 = b0·c1 − b1·c0`
>
> The right side is **small** (it only involves the little `c` values), even
> though you don't know `a`, `b0`, or `b1`!

Finding a **small** answer to a big system of equations is exactly what a
**lattice** is good at. A lattice is like a grid of points in a huge room; the
**LLL algorithm** is a robot that finds the point in that grid closest to the
origin (the "smallest" combination). That closest point reveals the `b` values,
and from them we can compute `a`.

This attack has a name: **Approximate Common Divisor (ACD)** — we are looking for
a number that *almost* divides all the outputs (it divides them except for the
small leftovers `c`).

---

## Step-by-step solution

### Step 0 — Understand the sizes

- `a` ≈ 256 bits (flag ≈ 32 bytes).
- `b` ≈ 256 bits, so `a·b` ≈ 512 bits.
- `c` ≈ 128 bits — **much smaller** than 512 bits. This gap is what makes the
  attack possible.

### Step 1 — Read the numbers

```python
import re
xs = [int(n) for n in re.findall(r'\d+', open('output.txt').read())]
print(len(xs), [x.bit_length() for x in xs[:3]])
# 15, [~509, ~512, ~511]
```

### Step 2 — Build the lattice (the "grid of equations")

We arrange the 15 numbers into a 15×15 matrix `M`:

- Row 0: `[2^129, x1, x2, …, x14]` — a scaling factor and all numbers except `x0`.
- Row `i` (for `i = 1..14`): `-x0` in column `i`, zeros elsewhere.

A combination of these rows looks like:

```
k0·row0 + Σ ki·rowi = [ k0·2^129 , k0·x1 − k1·x0 , k0·x2 − k2·x0 , … ]
```

If we choose `k0 = b0` and `ki = bi`, then using the cancellation above, every
entry equals `b0·ci − bi·c0` — a **small** number (~384 bits) — while
`b0·2^129` is also ~385 bits. So this combination is one of the shortest vectors
in the lattice, and LLL will find it for us.

### Step 3 — Run LLL

Install the lattice library and run the solver:

```bash
sudo pip3 install fpylll cysignals
python3 solution/solve.py
```

`solution/solve.py`:

```python
from fpylll import IntegerMatrix, LLL
import re

xs = [int(n) for n in re.findall(r'\d+', open('files/output.txt').read())]
rho = 128                       # c is ~128 bits
t = len(xs)                     # 15
M = IntegerMatrix(t, t)
M[0, 0] = 1 << (rho + 1)        # scaling: 2^129
for i in range(1, t):
    M[0, i] = xs[i]
    M[i, i] = -xs[0]

LLL.reduction(M)                # find the short vectors
```

### Step 4 — Read `b0` and recover `a`

Look at the first short vector `v`. Its first entry is `b0·2^129`, which is
**divisible by `2^129`**. Divide it out to get `b0`:

```python
for row in range(3):
    v = [M[row, j] for j in range(t)]
    if v[0] % (1 << 129) == 0:
        b0 = v[0] // (1 << 129)
        c0 = xs[0] % b0          # the small leftover
        a  = (xs[0] - c0) // b0  # THE FLAG, as an integer
```

### Step 5 — Verify and decode

A candidate `a` is correct only if **every** output leaves a small remainder:

```python
assert all((x % a) < (1 << 128) for x in xs)   # all small -> correct
flag = a.to_bytes((a.bit_length() + 7) // 8, 'big')
print(flag.decode())
```

Output:

```
b'shellmates{b4by_LLL_3ich_ya_galil}'
```

---

## Why it works (the deeper explanation)

The printed numbers satisfy `x_i ≡ c_i (mod a)`, with `c_i` tiny compared to `a`.
So `a` is an "approximate common divisor" of all the `x_i`. The classic
Howgrave-Graham ACD lattice encodes exactly the cross-products that cancel the
unknown large multipliers, turning "find a hidden divisor" into "find a short
vector", which LLL solves efficiently in dimension 15.

Because we have 15 samples (many more than the 2 needed for the identity), the
lattice is heavily over-determined, so the true short vector stands out clearly
and the verification step passes for all 15 numbers.

## Common pitfalls

- Using `2^128` instead of `2^129` as the scale can shift the balance; `rho+1`
  gives the small `c` side a little extra room and made the attack reliable here.
- Forgetting `abs()` / sign handling when reading LLL output: rows may come back
  negated. Use the divisibility test `v[0] % 2^129 == 0` and take the quotient.
- Trying to factor the numbers — impossible; the lattice avoids factoring entirely.

## Files

- `files/chall.py` — the generator
- `files/output.txt` — the 15 numbers
- `solution/solve.py` — the LLL attack (run with `python3 solution/solve.py`)
