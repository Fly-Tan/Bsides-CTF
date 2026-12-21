# 02 — The Rains of Castamere (Crypto, Hard)

**Flag:** `shellmates{dcd4eac106f7ec1c93aebae019fe8068}`

> ⚠️ **The `flag.txt` in the download is a fake.** The real flag comes from the live service. We use leaked *partial* bits of a hidden vector to recover it with a lattice attack, then AES-decrypt the real ciphertext.

---

## 1. The challenge

Source: `challenges/castamere_server.py`. The server:

- generates a 4-element secret vector `W`,
- builds `T`, a linear function of `W`,
- encrypts the flag with AES-ECB under a key derived from `secret = Σ W[i] << (sum of earlier D)`,
- gives you 5 **hints**, each a random linear combination of `T` plus a constant `b`, with only the *middle bits* revealed.

Menu:
```
1. Get parameters   → prints mod, M, ciphertext
2. Get hint         → prints a and hint
```

`hint = (val >> 31) & mask`, where `val = (Σ a_i·T_i + b) mod (2^127 − 1)`. The mask keeps bits 31..88 (58 bits) of a 127-bit number — so ~69 bits are hidden.

## 2. The idea (explain it like a kid)

Think of `T = (t1,t2,t3,t4)` as four secret numbers. Each hint is like a weighted sum of them plus a fixed secret `b`, but the answer has been **cut in half** — you only see the middle digits, like seeing `???12345???` on a receipt.

Here is the magic trick:

- Take the **difference** of two hints. The constant `b` cancels out!
- Each difference equals a known linear combination of `T`, **minus** a "wrapping" amount that is relatively small (because the hidden high/low parts are bounded).
- This turns into a **Hidden Number Problem**: find small unknowns `e_i` such that known equations hold modulo a prime.
- We solve it with **LLL lattice reduction** (`fpylll`), which finds unusually short vectors in a grid — effectively recovering the hidden parts.

Once we have enough of `T` and `b`, we solve for `W`, rebuild `secret`, derive the AES key, and decrypt.

## 3. Step-by-step solution

### Step 1 — Collect data from the live service

Use `scripts/castamere_solve.py`. It connects, selects `1` to get `mod`, `M`, `ciphertext`, then selects `2` five times to collect `(a, hint)` pairs.

### Step 2 — Set up the Hidden Number Problem

Let the prime `p = 2^127 − 1`, `k = 59` (the number of hidden low bits — bits 0..30 are dropped). We know:

```
val_i = (a_i · T + b) mod p
hint_i = (val_i >> 31) & mask
```

Write `val_i = hint_i·2^31 + y_i` where `y_i < 2^31` is the unknown low part (plus a bounded high part due to mod reduction). Substituting and taking differences between hints eliminates `b`, giving equations in the unknowns with small coefficients.

### Step 3 — Lattice reduction

Build a lattice whose short vector encodes the small unknowns, run LLL/BKZ, and read off the solution. The solver uses `fpylll.IntegerMatrix` + `LLL.reduction`, with matrix inversion mod `p` (`inv_matrix_mod`) to normalize the equations.

### Step 4 — Recover `W` and decrypt

From `T = M·W` (M is lower-triangular with 1s on the diagonal — see the source), invert to get `W`. Then:

```python
secret = sum(W[i] << sum(D[:i]) for i in range(4))   # D = [43,52,61,70]
key = sha256(long_to_bytes(secret)).digest()
pt  = AES.new(key, AES.MODE_ECB).decrypt(ciphertext)
```

We recovered (from a live run, saved in `challenges/../solution.json`):
```
W = [1131663216889, 1583652714866842, 2195824765802737555, 519938460032654826551]
secret = 47493181915564578510797798057825362788960149243913234563795465163001
```

### Step 5 — Decrypt

```python
from hashlib import sha256
from Crypto.Cipher import AES
from Crypto.Util.number import long_to_bytes

secret = 47493181915564578510797798057825362788960149243913234563795465163001
ct = bytes.fromhex('cda1e372...e912fe')
key = sha256(long_to_bytes(secret)).digest()
print(AES.new(key, AES.MODE_ECB).decrypt(ct))
```

→ `shellmates{dcd4eac106f7ec1c93aebae019fe8068}` (the **real** flag, not the fake file).

## 4. Under the hood

- This is the **Hidden Number Problem** (Boneh–Venkatesan): given several "noisy" linear congruences where some bits are hidden, recover the secret. LLL is the standard tool.
- The prime `p = 2^127 − 1` and the deliberate bit-window (drop 31 low, keep 58, hide ~38 high) are tuned so the lattice dimension is small and the attack is fast on a laptop.
- The matrix `M` is triangular so `W` is trivially recoverable once `T` is known — the lattice's real job is to recover `T`/`b`.

## 5. Complete workflow

1. Read source; identify the linear relation, the leak bits, and the AES key derivation.
2. Connect to live service, fetch `mod`, `M`, `ciphertext` and 5 hints.
3. Form the difference equations to eliminate `b`.
4. Build and reduce the lattice with LLL (`fpylll`) to recover the hidden values.
5. Reconstruct `T`, then `W` (invert triangular `M`), then `secret`.
6. Derive AES key with SHA-256 and decrypt the ciphertext → real flag.

## 6. Lesson learned

- A "hint" that reveals only *some* bits of a secret linear combination is still often enough — lattice attacks exploit this.
- Never trust bundled flags; always capture from the live instance.
- The Hidden Number Problem shows up in many CTFs (DSA nonces, ECDSA partial leaks, etc.).
