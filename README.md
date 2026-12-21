# BSides CTF — Solved Writeups

Beginner-friendly writeups for challenges solved across BSides CTF sessions
(BSides Algiers 2026 by Shellmates Club).

Each writeup explains:

- what the challenge asks for,
- which files are provided,
- the full step-by-step solve,
- why each step works in plain language,
- and the final flag.

A repeatable process is in [WORKFLOW.md](WORKFLOW.md).

---

## Folder structure

```
.
├── README.md                  # this file
├── WORKFLOW.md                # general "how to solve any CTF" guide
├── forensics/
│   └── challenges/
│       └── anonymous-launch/
│           ├── DESCRIPTION.md     # the challenge description
│           ├── WRITEUP.md         # full step-by-step solution
│           ├── files/             # files provided by the challenge
│           └── solution/          # scripts written during the solve
├── crypto/
│   └── challenges/
│       ├── camel/                 (same layout)
│       └── gauloises/             (same layout)
├── pwn/
│   └── challenges/64towhat/       (same layout)
├── web/
│   └── challenges/
│       ├── pickle-forge/          (same layout)
│       └── elden-lord-messmer/    # UNSOLVED: files + ANALYSIS.md only
├── reverse/
│   └── challenges/
│       ├── lastmission/
│       ├── codecracker/
│       ├── trickytricks/
│       └── edge-echo/
├── network/
│   └── challenges/
│       └── dead-air/              # UNSOLVED: analysis + note about missing files
└── blockchain/
    └── challenges/
        └── the-casbah-wraith/
```

Every challenge folder contains:

| File / folder | Meaning |
|---------------|---------|
| `DESCRIPTION.md` | The challenge text, quoted from the original. |
| `WRITEUP.md` | The complete solution, written for a beginner. |
| `files/` | Challenge files as provided (or a manifest if the binary is too large to commit). |
| `solution/` | Scripts and assembly written while solving. Present only if the challenge was solved. |

---

## All challenges

| # | Category | Challenge | Points | Status | Flag |
|---|----------|-----------|--------|--------|------|
| 1 | Forensics | [anonymous launch](forensics/challenges/anonymous-launch/) | 500 | Solved | `shellmates{s3://ec3-stage-6ae736f7/keytable-974347_...}` |
| 2 | Crypto | [Camel](crypto/challenges/camel/) | 475 | Solved | `shellmates{b4by_LLL_3ich_ya_galil}` |
| 3 | Pwn | [64ToWhat](pwn/challenges/64towhat/) | 500 | Solved | `shellmates{r3tf_t0_0x23_0ld_sch00l_sysc4lls}` |
| 4 | Web | [Pickle Forge](web/challenges/pickle-forge/) | 500 | Solved | `shellmates{p1ckl3_f0rg3d_s3ss10n_rc3}` |
| 5 | Web | [Elden Lord: Messmer](web/challenges/elden-lord-messmer/) | 500 | **Unsolved** | — |
| 6 | Reverse | [LastMission](reverse/challenges/lastmission/) | 50 | Solved | `shellmates{th3_l4st_fr4m3_n3v3r_l13s}` |
| 7 | Reverse | [CodeCracker](reverse/challenges/codecracker/) | 50 | Solved | `shellmates{w3lc0m3_t0_th3_cr3w_r00k13}` |
| 8 | Reverse | [TrickyTricks](reverse/challenges/trickytricks/) | 500 | Solved | `shellmates{4n07h3r_7r1ck_up_my_sl33v3}` |
| 9 | Reverse | [Edge_echo](reverse/challenges/edge-echo/) | 500 | Solved | `shellmates{3dg3_3ch03s_p0st_1337}` |
| 10 | Blockchain | [The Casbah Wraith](blockchain/challenges/the-casbah-wraith/) | 500 | Solved | Revealed by the CTF platform after solve |
| 11 | Crypto | [Gauloises](crypto/challenges/gauloises/) | 50 | Solved | `shellmates{4f02cb4cdb34fdd82694cc260a153fcc}` |
| 12 | Network | [Dead Air](network/challenges/dead-air/) | — | **Unsolved** (analyzed) | — |

For unsolved challenges we still commit every source file we have:

- **Elden Lord: Messmer** — complete runnable source in `files/` plus `ANALYSIS.md`.
- **Dead Air** — analyzed but not solved; the original files were not preserved,
  so the folder contains `DESCRIPTION.md`, `ANALYSIS.md` and a note in `files/`
  explaining what is missing. If you have the original files, please add them.

---

## Main tricks by category

### Forensics
- Recover deleted files from ext4 (`fls`, `icat`, raw-byte carving).
- Decrypt TLS 1.3 using a recovered key log (`tshark -o tls.keylog_file:...`).
- Correlate proxy / orchestrator / warehouse logs to rebuild the incident.

### Crypto
- Spot `x_i = a·b_i + small_i` → Approximate Common Divisor.
- Build the ACD lattice and run LLL (`fpylll`) to recover the secret.
- Recover RSA primes from mixed 32-bit chunk leaks by solving bit by bit with carries (Gauloises).

### Pwn
- Read the seccomp filter exactly; find the ABI or syscall number it forgot.
- Bypass with 32-bit `int 0x80` syscalls (`open` + `sendfile`).

### Web
- Decode Flask session cookies; look for reused secrets.
- Forge a signed cookie → pickle deserialization RCE reflected in an error.

### Reverse
- Identify magic bytes (ELF / PE / AppImage), unpack (UPX / asar),
  find hidden sections, decrypt blobs with keys derived from the program's own logic.

### Blockchain
- Read `Setup.sol` first; `isSolved()` is the real goal.
- Map storage, find access-control bugs, deploy a small exploit contract.

---

## Security note

Never commit real credentials:

- RPC URLs containing instance tokens
- Private keys or mnemonics
- GitHub personal access tokens
- Session cookies

Use placeholders such as `<RPC_URL>`, `<PRIVATE_KEY>`, `<SETUP_ADDRESS>`.

Each writeup uses simple analogies so a beginner can follow along.
