# Gauloises — Crypto (50 points, 8 solves)

> **Description:** *Izouss would have loved this challenge*
> **Author:** krypt00
> **Service:** `nc crypto-gauloises.challenges.bsides.shellmates.club 11104`
> **Flag:** `shellmates{4f02cb4cdb34fdd82694cc260a153fcc}`

---

## 1. What you are given

The challenge page gives you a network service and a ZIP with four files:

| File | What it is |
|---|---|
| `server.py` | The exact Python program running behind `nc` |
| `flag.txt` | A fake flag used for local testing |
| `Dockerfile` | How the service is built (Python 3.12 + `pycryptodome`) |
| `docker-compose.yml` | Exposes the service on port 1732 inside Docker |

When you connect with `nc`, the server prints something like this (numbers are
different every time):

```
n = 7935963936637133748156317621395...
e = 17
w = [797703449877, 366665624621, 45175822771, ...]
p =
```

Your job: **send the two secret numbers `p` and `q`**. If they are right, the
server prints the flag. You have 5 seconds after the numbers are printed.

---

## 2. The tiny bit of RSA you need

Do not worry — you only need three ideas.

### 2.1 Two secret numbers make one public number

The server picks two big **prime numbers** `p` and `q` (imagine two secret
LEGO bricks). It multiplies them:

```
n = p × q
```

`n` is public. `p` and `q` are secret. Multiplying is easy; splitting `n` back
into `p` and `q` is very hard — that is the basis of RSA.

### 2.2 The public exponent

`e = 17`. The server makes two helper numbers:

```
dp = the inverse of 17 modulo (p-1)
dq = the inverse of 17 modulo (q-1)
```

“Inverse” means: if you multiply `17 × dp` and divide by `p-1`, the remainder
is 1. In equation form:

```
17 × dp = 1 + k × (p - 1)
17 × dq = 1 + l × (q - 1)
```

Here `k` and `l` are small whole numbers between 1 and 16. Think of them as
“how many times `p-1` fits into `17×dp`”. We do not know them at first, but
there are only 16 possibilities, so we can try them all.

### 2.3 Chunks

A 512-bit number is too big to handle at once, so the server cuts `p`, `q`,
`dp`, `dq` into **16 pieces of 32 bits each** — like cutting a long string
into 16 equal short strings:

```
p  = P[0]  + P[1]·2^32  + P[2]·2^64  + ... + P[15]·2^480
q  = Q[0]  + Q[1]·2^32  + ...
dp = DP[0] + DP[1]·2^32 + ...
dq = DQ[0] + DQ[1]·2^32 + ...
```

---

## 3. The leak — the `w` list

For every piece `i`, the server computes:

```python
w[i] = (P[i] ^ (DP[i] >> 3)) + ((Q[i] ^ DQ[i]) << 8) + (P[i] & Q[i])
```

Symbols:

- `^` is XOR (bit-by-bit “are they different?”)
- `&` is AND (bit-by-bit “are both 1?”)
- `>> 3` means “drop the last 3 bits”
- `<< 8` means “append 8 zero bits at the end”

So each `w[i]` is a cooked mixture of four secret pieces. It looks messy, but
it is **deterministic**: if we guess `P[i]` and `Q[i]`, we can work out what
`DP[i]` and `DQ[i]` must be, and therefore what `w[i]` should be. If it does
not match, our guess was wrong.

The challenge is that each piece has 32 bits, so guessing a whole piece at
once means `2^32` possibilities — too many. The trick is to guess **one bit at
a time**.

---

## 4. The clever idea: solve it bit by bit

Imagine you are guessing a secret number, but you are allowed to ask “is the
first bit right? then is the second bit right?” and so on. At each step there
are only 4 choices (bit of `p` = 0/1, bit of `q` = 0/1), and several checks
throw away the wrong ones immediately.

We walk from the **least significant bit** (bit 0) to bit 511. At bit number
`t` we keep four “carry” values:

| Carry | Meaning |
|---|---|
| `cp` | carry from adding up the products when multiplying `p × q` |
| `cdp` | carry from computing `17 × dp` |
| `cdq` | carry from computing `17 × dq` |
| `cw` | carry from adding the three terms inside `w[i]` |

### Check 1 — the multiplication

Bit `t` of `p × q` must equal bit `t` of `n`. We know all earlier bits of `p`
and `q`, so we can compute the sum

```
p_0·q_t + p_1·q_{t-1} + ... + p_t·q_0 + carry
```

and keep only its parity (odd/even). About half of the guesses die here.

### Check 2 — the `dp` relation

Because `17 = 1 + 16`, multiplying `dp` by 17 is the same as adding `dp` and
`dp` shifted left by 4 places:

```
17 × dp  =  dp + (dp << 4)
```

So bit `t` of `17×dp` is:

```
dp_t + dp_{t-4} + carry
```

But `17×dp = k×p - (k-1)`. Since we already guessed the bits of `p`, the right
side has a known bit at position `t`. That tells us exactly which value
`dp_t` must have (0 or 1). If neither works, that guess of `p` is impossible.

The same check is done for `dq` with `q`.

### Check 3 — the `w` formula

`w[i]` is built from 32-bit chunks, but we are working bit by bit. Bit `b` of
the term `P[i] ^ (DP[i] >> 3)` needs bit `b+3` of `DP[i]`. So bit `b` of `w`
only becomes known **three bits later**, when we reach bit `b+3`. We simply
remember `w`'s addition carry and check bit `b` at that moment. After bit 31
of a chunk we also check bits 29–40 (the `<< 8` part can reach bit 39).

### Check 4 — find `k` and `l`

`k` and `l` are between 1 and 16. We try all 256 pairs. Wrong pairs die in
the first few bits, so this costs almost nothing. On the live challenge the
correct pair was `k = 11, l = 4` (it changes every connection).

---

## 5. Putting it together — the algorithm

For each `k` in 1…16 and `l` in 1…16:

1. Start a stack with bit 0, all prefixes empty, all carries 0.
2. Pop a state. Try `p_t, q_t` in `{0,1}` (force both to 1 at bit 0, because
   primes bigger than 2 are odd).
3. Derive `dp_t` from the `dp` equation, and `dq_t` from the `dq` equation.
4. Check the multiplication bit against `n`.
5. Check the currently available bit of `w`.
6. If every check passes, push the new state (bit `t+1`) onto the stack.
7. When `t = 512`, verify the three full equations exactly:
   `17·dp = 1 + k(p-1)`, `17·dq = 1 + l(q-1)`, `p·q = n`.
8. The first state that passes all of them gives `p` and `q`.

In practice only a few thousand states are ever visited and the whole search
takes well under one second in Python.

**Why it is fast:** every bit adds 4 possible branches, but the three checks
remove about 8 bits' worth of possibilities, so on average only one branch
survives each step.

---

## 6. Complete workflow to solve it yourself

### Step 1 — get the files

Download `dist.zip` from the challenge page and unpack it:

```bash
unzip dist.zip -d dist
cat dist/server.py
```

### Step 2 — understand the service

Connect once and save the output:

```bash
nc crypto-gauloises.challenges.bsides.shellmates.club 11104 | tee challenge.txt
```

You will see `n`, `e`, `w` and the `p = ` prompt.

### Step 3 — test locally (very important!)

Run the provided server locally with its fake flag:

```bash
cd dist
python3 -u server.py
```

Because you control the source, you can print `p`, `q`, `dp`, `dq` and check
your solver against a case where you know the answer. This is how the bit-by-bit
checks above were verified.

### Step 4 — run the solver

```bash
python3 solve.py
```

Expected output:

```
Received n (1023 bits), e = 17, w = 16 chunks
Recovered p and q (k=11, l=4); sending them
q = Well done here is your flag: shellmates{4f02cb4cdb34fdd82694cc260a153fcc}
```

### Step 5 — submit the flag

Paste the flag into the CTFd challenge page.

---

## 7. Files in this folder

- `DESCRIPTION.md` — the original challenge text and metadata.
- `WRITEUP.md` — this document.
- `files/` — the four files provided in `dist.zip`.
- `solution/solve.py` — the finished, commented solver (standard library only).
- `flag.txt` (in `files/`) is a **fake** flag; the real flag is in the table above.

---

## 8. Glossary for total beginners

| Word | Simple meaning |
|---|---|
| Prime | A number divisible only by 1 and itself (like 7, 11, 13) |
| Modulo | The remainder after division (`17 mod 5 = 2`) |
| Inverse | The number that “undoes” a multiplication under modulo |
| XOR | A bit operation: output 1 if the two input bits are different |
| AND | A bit operation: output 1 only if both input bits are 1 |
| Carry | The extra value passed to the next column when adding |
| Bit | A single 0 or 1 |
| Chunk | A small fixed-size piece of a big number (here 32 bits) |
