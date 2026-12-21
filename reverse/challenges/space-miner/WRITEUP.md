# 09 — Space Miner (Reverse + Web, Medium)

**Flag:** `shellmates{m1n3_1000_1s_just_4_sugg3st10n}`

> Only a binary is given (no service address in the handout). Reversing it reveals a hidden HTTP API. We talk to that API directly and claim the flag for "mining 1000" — without ever playing the game.

---

## 1. The challenge

Files: a single stripped, PIE binary `spaceminer` (~228 KB) and a LICENSE. Running `strings` on it reveals an OpenGL/GLFW game and, crucially, web-related strings:

```
http://reverse-spaceminer.challenges.bsides.shellmates.club:11500
SPACEMINER_SERVER
/token
/score
score=%u
Authorization: Bearer ...
```

So the game reports your score to a server. The goal text "MINE 1000 TO WIN" hints that a score of 1000 gets the flag.

## 2. The idea (explain it like a kid)

The game is just a messenger: it takes your score, wraps it in an HTTP request, and mails it to a server. The server checks the score and, if it is high enough, mails back the flag.

Why play the game for hours when we can **write the letter ourselves**? We reverse-engineer the exact "letter format" (the HTTP requests) from the binary, then send our own request saying "my score is 1000".

## 3. Reversing the protocol

### Step 1 — Locate the strings

```bash
strings -t x spaceminer | grep -E 'token|score|http|SPACEMINER|Bearer'
```

Key offsets (in `.rodata`, which maps offset = virtual address here):

| String | Offset |
|--------|--------|
| `SPACEMINER_SERVER` | `0x3454f` |
| `token` (JSON field) | `0x34597` |
| `/token` | `0x34596` |
| `score=%u` | `0x345a1` |
| `/score` | `0x345aa` |
| full URL | `0x34600` |

### Step 2 — Disassemble the two HTTP functions

```bash
objdump -d -M intel spaceminer | less
```

- Function near `0xfc70` issues a **GET `/token`** and parses a `token` field from the response into a global buffer. Server can be overridden via the `SPACEMINER_SERVER` environment variable.
- Function near `0xfcf0` builds the body `score=%u`, sets `Authorization: Bearer <token>`, and **POSTs to `/score`**, then parses the response body (the flag) with a format string.

### Step 3 — Reconstruct the two-step protocol

1. `GET /token` → returns a token (checks HTTP 200, parses the `token` field).
2. `POST /score` with header `Authorization: Bearer <token>` and body `score=1000` → response contains the flag.

## 4. Step-by-step solution

```python
import requests

BASE = "http://reverse-spaceminer.challenges.bsides.shellmates.club:11500"

# Step 1: get a token
tok = requests.get(BASE + "/token", timeout=10)
token = tok.json()["token"]   # (or however the field is named in the JSON)

# Step 2: submit a fabricated high score
r = requests.post(
    BASE + "/score",
    headers={"Authorization": "Bearer " + token},
    data={"score": 1000},
    timeout=10,
)
print(r.text)
```

Output contains: `shellmates{m1n3_1000_1s_just_4_sugg3st10n}`

> The flag "m1n3_1000_1s_just_4_sugg3st10n" even admits it: 1000 is just a suggested goal — the server trusts whatever score you send.

## 5. Under the hood

- The server does not verify that you actually played the game. It trusts the client-submitted score.
- The token is an anti-CSRF / session token; you still need to fetch one, but it is freely given by `GET /token`.
- This is a classic **client-side trust** bug: any value the client computes can be forged by an attacker talking to the API directly.

## 6. Complete workflow

1. `file spaceminer` → stripped PIE ELF; `strings` to find URLs and endpoints.
2. Use `strings -t x` + `readelf -S` to map string offsets to vaddrs (here identical).
3. `objdump -d -M intel` and search for RIP-relative references to those addresses.
4. Identify the request functions: GET `/token`, POST `/score` with Bearer token and `score=%u`.
5. Reimplement the two HTTP calls in Python with `score=1000`.
6. Capture the flag from the response.

## 7. Lesson learned

- Never trust data sent by a client (scores, prices, user IDs) without server-side validation.
- Reverse engineering a thin client often reduces to reading its `strings` and disassembling a couple of functions.
- Environment variables (here `SPACEMINER_SERVER`) are a handy hint about configurable backends.
