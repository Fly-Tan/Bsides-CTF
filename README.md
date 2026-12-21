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

### Reference writeups (external)

- **All writeups (general index):** https://marouanemess.github.io/ctf-writeups/index.html#writeups
- **Reverse Engineering:** https://marouanemess.github.io/ctf-writeups/categories/rev.html
- More category and event pages: [REFERENCES.md](REFERENCES.md)

Want to run the challenges again? Each challenge that originally needed a live
service has a `local-instance/` folder **inside its own challenge folder**, so
every recreated instance stays with the challenge it belongs to. See
[`LOCAL_INSTANCES.md`](LOCAL_INSTANCES.md) for the full list and usage notes.
Every replica uses a placeholder flag you can swap out.

---

## Folder structure

```
.
├── README.md                  # this file
├── WORKFLOW.md                # general "how to solve any CTF" guide
├── <category>/challenges/<challenge>/
│   ├── local-instance/        # recreated live service (where applicable)
│   ├── files/                 # files provided by the challenge
│   ├── solution/              # scripts written during the solve
│   ├── DESCRIPTION.md
│   └── WRITEUP.md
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
│       ├── gauloises/             (same layout)
│       ├── rains-of-castamere/
│       ├── baby-ecc/
│       ├── four-of-a-kind/
│       └── zucker/
├── pwn/
│   └── challenges/
│       ├── 64towhat/              (same layout)
│       ├── babyret2win/
│       ├── babyheap/
│       ├── babybof/
│       └── fauxpassport/
├── web/
│   └── challenges/
│       ├── pickle-forge/          (same layout)
│       └── elden-lord-messmer/    # UNSOLVED: files + ANALYSIS.md only
├── reverse/
│   └── challenges/
│       ├── lastmission/
│       ├── codecracker/
│       ├── trickytricks/
│       ├── edge-echo/
│       ├── theescape/
│       ├── space-miner/
│       └── tetris/
├── misc/
│   └── challenges/
│       └── couch-potato/          # teletext + IR + HDMI-CEC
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
| 12 | Crypto | [The Rains of Castamere](crypto/challenges/rains-of-castamere/) | — | Solved | `shellmates{dcd4eac106f7ec1c93aebae019fe8068}` |
| 13 | Crypto | [Baby ECC](crypto/challenges/baby-ecc/) | — | Solved | `shellmates{h4D_a_n1C3_W4RMuP?}` |
| 14 | Crypto | [Four Of A Kind](crypto/challenges/four-of-a-kind/) | — | Solved | `shellmates{th3_4byss_g4z3s_b4ck}` |
| 15 | Crypto | [Zucker](crypto/challenges/zucker/) | — | Solved | `shellmates{h1dd3n_h4rm0ny_b34ts_th3_0bv10us}` |
| 16 | Pwn | [BabyRet2Win](pwn/challenges/babyret2win/) | — | Solved | `shellmates{r3turn_t0_s3nd3r_r3turn_t0_w1n}` |
| 17 | Pwn | [BabyHeap](pwn/challenges/babyheap/) | — | Solved | `shellmates{h34p_chunks_l1v3_n3xt_d00r_t00}` |
| 18 | Pwn | [BabyBof](pwn/challenges/babybof/) | — | Solved | `shellmates{st4ck_n31ghb0urs_c4n_b3_n01sy}` |
| 19 | Pwn | [FauxPassport](pwn/challenges/fauxpassport/) | — | Solved | `shellmates{0ff_by_0n3_s1gn4tur3_f0rg3d_th3_st4mp}` |
| 20 | Reverse | [TheEscape](reverse/challenges/theescape/) | — | Solved | `shellmates{n0_r04dbl0ck_st0ps_th3_cr3w}` |
| 21 | Reverse | [Space Miner](reverse/challenges/space-miner/) | — | Solved | `shellmates{m1n3_1000_1s_just_4_sugg3st10n}` |
| 22 | ML / Privacy | [Patchwork](ml/challenges/patchwork/) | — | Solved | `shellmates{gr4d13nts_n3v3r_f0rg3t}` |
| 23 | Network | [Dead Air](network/challenges/dead-air/) | — | **Unsolved** (analyzed) | — |
| 24 | Reverse | [tetris](reverse/challenges/tetris/) | 250 | In progress | — |
| 25 | Misc | [couch potato](misc/challenges/couch-potato/) | 343 | Solved, flag unconfirmed | `flag{coffee_custard_cake_glazed_with_clotted_cream_and_berries}` (candidate — platform rejected this value) |

### Unsolved challenges (documented with description, provided files and analysis)

Even the challenges that were **not** solved are kept in the repo, with their
description, the original files, and all analysis notes so far — so a future
solver can continue from where we stopped:

- [Elden Lord: Messmer](web/challenges/elden-lord-messmer/) — Web / SSTI. Complete
  runnable source in `files/`, plus `DESCRIPTION.md`, `ANALYSIS.md`, a full
  `WRITEUP.md` (the Jinja2 filter-only SSTI payload works locally and reads a
  fake flag) and `solution/`. The live Flask backend is gated behind an Express
  game portal, so the remote flag was never captured.
- [Dead Air](network/challenges/dead-air/) — network steganography, analyzed but
  not solved. The original files were not preserved, so the folder contains
  `DESCRIPTION.md`, `ANALYSIS.md` and a note in `files/` explaining what is
  missing. If you have the original files, please add them.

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
- ECDSA nonce reuse → solve two linear equations for the private key (Baby ECC).
- Birthday / meet-in-the-middle on truncated hashes that XOR to zero (Four Of A Kind).
- Coppersmith small-root attack for small padding with `e = 3` (Zucker).

### Pwn
- Read the seccomp filter exactly; find the ABI or syscall number it forgot.
- Bypass with 32-bit `int 0x80` syscalls (`open` + `sendfile`).
- Stack overflow → overwrite the saved return address with `win()`.
- Heap overflow into a neighbouring chunk / adjacent struct field.
- Fastbin dup (double-free) + off-by-one to forge an overlapping chunk.

### Web
- Decode Flask session cookies; look for reused secrets.
- Forge a signed cookie → pickle deserialization RCE reflected in an error.

### Reverse
- Identify magic bytes (ELF / PE / AppImage), unpack (UPX / asar),
  find hidden sections, decrypt blobs with keys derived from the program's own logic.
- Rebuild an AES-GCM key from fixed values found in source instead of playing the game.
- `strings` a stripped binary to find a hidden HTTP API, then call it directly.

### ML / Privacy
- Deep Leakage from Gradients (iDLG): reconstruct private training images
  from the gradients alone, then assemble the pieces.

### Misc
- Decode RC-5 from a logic-analyser capture (biphase, 14 bits, toggle bit) and
  map command numbers with the service manual.
- Decode HDMI-CEC bit-banging: 3.7 ms start bit, 2.4 ms data bits, opcode
  `0x64` = `Set OSD String` (the hint channel).
- Parse `.t42` teletext: Hamming 8/4 addresses, row 0 header (page, subpage,
  clock `HH:MM/SS`), row 27 = hidden Fastext links.
- Rebuild teletext block-mosaic characters into 80×9 pixel bitmaps to read the
  concealed 5×7 text, then use CRC-8 checksums to pick the right fragments.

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
