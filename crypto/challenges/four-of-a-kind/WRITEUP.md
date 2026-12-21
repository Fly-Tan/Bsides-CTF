# 11 — Four Of A Kind (Crypto, Medium)

**Flag:** `shellmates{th3_4byss_g4z3s_b4ck}`

> Find four different inputs whose 64-bit truncated SHA-256 hashes XOR to zero. This is a **birthday attack** on a 22-bit condition — solved with sorting and a meet-in-the-middle trick.

---

## 1. The challenge

Source: `challenges/fourofakind_server.py`:

```python
salt = os.urandom(8)
H = lambda x: int.from_bytes(sha256(salt + x).digest()[:8], "big")
print(f"salt = {salt.hex()}")
xs = [bytes.fromhex(input(f"card {i} > ")) for i in range(4)]
hs = [H(x) for x in xs]
if len(set(hs)) == 4 and hs[0] ^ hs[1] ^ hs[2] ^ hs[3] == 0:
    print(FLAG)
```

We are given the salt and must submit 4 inputs. Their 64-bit hashes must be **distinct** and XOR to **zero**.

## 2. The idea (explain it like a kid)

XOR has a special property: `a ⊕ b ⊕ a ⊕ b = 0`. So if we can find **two pairs** of inputs whose hashes share the same low 22 bits, then:

```
pair 1: h1 ⊕ h2 = d    (some 64-bit difference)
pair 2: h3 ⊕ h4 = d    (same difference)
⇒ h1 ⊕ h2 ⊕ h3 ⊕ h4 = d ⊕ d = 0
```

Why low 22 bits? Because matching a *full* 64-bit XOR would take ~2^32 work. We only need two pairs with the **same XOR value**, not a specific one. By hashing ~2^23 inputs and looking at the low 22 bits of each hash, the birthday paradox guarantees many collisions in those 22 bits. Among the collided groups, we find two pairs with equal full XOR values.

The flag name "the abyss gazes back" nods to the birthday-paradox collision search.

## 3. The birthday math

- We compute `N = 2^23 ≈ 8.4 million` hashes `H(i)` for `i = 0..N−1` (4-byte inputs).
- Take the low `t = 22` bits as a "bucket key". With 2^23 items into 2^22 buckets, collisions are plentiful.
- For each run of items sharing a bucket key, compute all pairwise full XORs `h_i ⊕ h_j` and group by that XOR value.
- Find two different pairs `(i,j)` and `(k,l)` with the **same** XOR value and four distinct indices → that is our answer.

## 4. Step-by-step solution

The full solver is `scripts/fourofakind_solve.py`. Key parts:

```python
N, t = 1 << 23, 22
mask = (1 << t) - 1

# 1. hash N inputs and bucket by low 22 bits
hs = np.empty(N, dtype=np.uint64)
for i in range(N):
    hs[i] = int.from_bytes(hashlib.sha256(salt + i.to_bytes(4,'big')).digest()[:8],'big')
keys = hs & np.uint64(mask)
order = np.argsort(keys, kind='stable')
S, K, I = hs[order], keys[order], order.astype(np.uint32)

# 2. adjacent differences within a bucket are candidate pair-XORs
parts_x, parts_i, parts_j = [], [], []
for d in range(1, 25):
    m = K[:-d] == K[d:]
    if m.any():
        parts_x.append(S[:-d][m] ^ S[d:][m])
        parts_i.append(I[:-d][m]); parts_j.append(I[d:][m])
px = np.concatenate(parts_x); pi = ...; pj = ...

# 3. sort pair-XORs; find two equal values with 4 distinct indices
o2 = np.argsort(px, kind='stable')
sx, si, sj = px[o2], pi[o2], pj[o2]
pos = np.nonzero(sx[1:] == sx[:-1])[0]
for p in pos:
    q = {int(si[p]), int(sj[p]), int(si[p+1]), int(sj[p+1])}
    if len(q) == 4:
        quad = sorted(q); break

# 4. submit the four 4-byte inputs
payload = ''.join(f"{i.to_bytes(4,'big').hex()}\n" for i in quad).encode()
s.sendall(payload)
```

This runs in a few seconds with NumPy. It verifies:

```python
vals = [H(i) for i in quad]
assert vals[0]^vals[1]^vals[2]^vals[3] == 0 and len(set(vals)) == 4
```

## 5. Under the hood

- **Birthday paradox**: with ~2^23 samples and 2^22 buckets, you expect thousands of bucket collisions — far more than needed.
- We match the low 22 bits only to *find candidates cheaply*. The actual equality we need is on the **full** 64-bit XOR (`d`), which we then check by sorting pair-XORs.
- Using NumPy vectorized hashing/sorting makes ~8M hashes feasible in seconds instead of minutes.

## 6. Complete workflow

1. Read source: note `H` uses salt + input, 64-bit truncated hash, condition = XOR zero.
2. Choose `N=2^23`, `t=22` for the birthday search.
3. Hash N inputs, bucket by low `t` bits (sort-based grouping).
4. Generate pair-XORs of collided neighbors, sort them, find two pairs with equal XOR and 4 distinct indices.
5. Verify distinctness and zero-XOR, then submit the four hex inputs to the service.

## 7. Lesson learned

- To make four values XOR to zero, find two pairs with the same XOR — much easier than solving directly.
- Birthday attacks turn "impossible" 64-bit conditions into feasible ones by relaxing to a smaller matching window.
- Vectorize bulk hashing with NumPy when performance matters.
