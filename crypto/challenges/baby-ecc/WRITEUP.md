# 06 — Baby ECC (Crypto, Easy)

**Flag:** `shellmates{h4D_a_n1C3_W4RMuP?}`

> "Ops! They reused the same random nonce for two signatures." Reusing the nonce in ECDSA is a classic fatal mistake — it lets anyone recover the private key with simple algebra.

---

## 1. The challenge

Source: `challenges/babyecc_chall.py`. The private key `d` **is** the flag (converted to a number). The server signs two different messages but uses the **same nonce `k`**:

```python
d = bytes_to_long(flag)
k = randbelow(n - 1) + 1          # one nonce...

r1, s1, z1 = sign(msg1, d, k)
r2, s2, z2 = sign(msg2, d, k)      # ...reused! "Ops!"
```

We are given `r, s1, s2, z1, z2, n` in `challenges/babyecc_output.txt`.

## 2. The idea (explain it like a kid)

ECDSA signing is like making a locked note:

```
s = (z + r·d) / k   (mod n)
```

- `d` = secret key (the flag) — we want this.
- `k` = a random one-time number (the "nonce").
- `z` = a hash of the message (we know it).
- `r` = comes from `k` (we know it).
- `s` = the signature (we know it).

If `k` is used **twice** for two different messages, we get two equations:

```
s1·k = z1 + r·d
s2·k = z2 + r·d
```

Subtract them and `r·d` cancels out, leaving an equation with **only `k` unknown**. Solve for `k`, then plug back in to get `d`. That's the whole trick.

## 3. The math

From the two equations:

```
s1·k − z1 = r·d
s2·k − z2 = r·d
```

Subtract:

```
(s1 − s2)·k = z1 − z2
        k = (z1 − z2) / (s1 − s2)   (mod n)
```

Then from the first equation:

```
d = (s1·k − z1) / r   (mod n)
```

Division "mod n" means multiplying by the modular inverse, which Python does with `pow(x, -1, n)`.

## 4. Step-by-step solution

```python
from Crypto.Util.number import long_to_bytes

vals = {}
for line in open('output.txt'):
    k, v = line.split('=')
    vals[k.strip()] = int(v.strip())

r  = vals['r']; s1 = vals['s1']; s2 = vals['s2']
z1 = vals['z1']; z2 = vals['z2']; n  = vals['n']

# Step 1: recover the reused nonce k
k = (z1 - z2) * pow(s1 - s2, -1, n) % n

# Step 2: recover the private key d (which is the flag as a number)
d = (s1 * k - z1) * pow(r, -1, n) % n

print(long_to_bytes(d))
```

Output: `b'shellmates{h4D_a_n1C3_W4RMuP?}'`

## 5. Under the hood

The security of ECDSA relies on `k` being **unique and unpredictable** for every signature. If `k` repeats:

- an attacker can compute `k` directly (as shown),
- then compute `d`,
- then forge any signature they want.

This is not a theoretical concern — it has broken real systems (e.g. the PlayStation 3 signing key, and some Android Bitcoin wallets) where random number generators were faulty.

## 6. Complete workflow

1. Collect signatures that might share a nonce (same `r` value is the giveaway — here both use the same `r`).
2. Check: `r1 == r2` → likely same `k`.
3. Compute `k = (z1−z2)/(s1−s2) mod n`.
4. Compute `d = (s1·k−z1)/r mod n`.
5. Convert `d` to bytes → the flag.

## 7. Lesson learned

- **Never reuse an ECDSA nonce.** Use a fresh cryptographically secure random `k` each time (RFC 6979 deterministic nonces are a safe choice).
- Spotting nonce reuse is easy: two signatures with identical `r` on the same curve/key.
