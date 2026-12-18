# Bsides CTF - Solved Writeups

Beginner-friendly writeups for challenges solved across BSides CTF sessions
(BSides Algiers 2026 reversing/blockchain, and the BSides Shellmates CTF
forensics / crypto / pwn / web challenges).

Each writeup explains:

- what the challenge asks for
- which files are involved
- the full step-by-step solve
- why each step works, in plain language
- the final flag

A repeatable reverse-engineering process is in [WORKFLOW.md](WORKFLOW.md).

## Solved challenges

| # | Challenge | Category | Points | Flag | Writeup |
|---|-----------|----------|--------|------|---------|
| 1 | LastMission | reversing / warmup | 50 | `shellmates{th3_l4st_fr4m3_n3v3r_l13s}` | [writeups/01-LastMission.md](writeups/01-LastMission.md) |
| 2 | CodeCracker | reversing / warmup | 50 | `shellmates{w3lc0m3_t0_th3_cr3w_r00k13}` | [writeups/02-CodeCracker.md](writeups/02-CodeCracker.md) |
| 3 | TrickyTricks | reversing | 500 | `shellmates{4n07h3r_7r1ck_up_my_sl33v3}` | [writeups/03-TrickyTricks.md](writeups/03-TrickyTricks.md) |
| 4 | Edge_echo | reverse engineering / malware analysis | - | `shellmates{3dg3_3ch03s_p0st_1337}` | [writeups/Edge_echo.md](writeups/Edge_echo.md) |
| 5 | The Casbah Wraith | blockchain / Solidity | - | Revealed by the CTF platform after solve | [writeups/The_Casbah_Wraith.md](writeups/The_Casbah_Wraith.md) |
| 6 | anonymous launch | forensics / TLS | 500 | `shellmates{s3://ec3-stage-6ae736f7/keytable-974347_...}` | [writeups/01-anonymous-launch/](writeups/01-anonymous-launch/) |
| 7 | Camel | crypto (lattices) | 475 | `shellmates{b4by_LLL_3ich_ya_galil}` | [writeups/02-camel/](writeups/02-camel/) |
| 8 | 64ToWhat | pwn / shellcode | 500 | `shellmates{r3tf_t0_0x23_0ld_sch00l_sysc4lls}` | [writeups/03-64towhat/](writeups/03-64towhat/) |
| 9 | Pickle Forge | web / deserialization | 500 | `shellmates{p1ckl3_f0rg3d_s3ss10n_rc3}` | [writeups/04-pickle-forge/](writeups/04-pickle-forge/) |

`Dead Air` (network steganography) was analyzed but not solved, so it is not presented as a solved writeup.

## Repository layout

```text
writeups/
├── 01-LastMission.md
├── 02-CodeCracker.md
├── 03-TrickyTricks.md
├── Edge_echo.md
├── The_Casbah_Wraith.md
├── 01-anonymous-launch/      # forensics / TLS
├── 02-camel/                 # crypto / LLL lattice
├── 03-64towhat/              # pwn / seccomp bypass
└── 04-pickle-forge/          # web / pickle RCE
challenges/
└── the-casbah-wraith/
    ├── Setup.sol
    ├── CasbahCrypt.sol
    └── Exploit.sol
scripts/
└── edge_echo/
    ├── decode.py
    ├── decrypt.py
    └── rc4.py
WORKFLOW.md
```

## Main tricks

- **LastMission:** UPX-packed ELF, action state machine, AES-GCM key from the action sequence.
- **CodeCracker:** Electron `app.asar`, XOR flag with a repeating 3-digit code.
- **TrickyTricks:** encrypted `.tricky` section, anti-debugging, RC4 key from the OS name.
- **Edge_echo:** Windows PE, hidden encrypted blob, RC4-style decryption.
- **The Casbah Wraith:** read `isSolved()` first, find a logic/access-control bug, deploy an exploit contract.
- **anonymous launch:** recover a deleted TLS key log from an ext4 image, decrypt TLS 1.3, correlate logs to find the injected job config and leaked service credentials.
- **Camel:** Approximate Common Divisor solved with the LLL lattice reduction (secret = the flag).
- **64ToWhat:** seccomp filter checks syscall `nr` but not `arch` — bypass with 32-bit `int 0x80` syscalls (`open`+`sendfile`).
- **Pickle Forge:** SSO client secret reused as Flask session key → forge cookie → pickle deserialization RCE reflected in an error message.

## General workflow: reverse engineering

1. Identify the file type from magic bytes (`MZ` = Windows PE, `7f 45 4c 46` = Linux ELF).
2. Look at imports or symbols to learn what the program can do.
3. Find hidden data in unusual sections or encoded strings.
4. Decrypt the blob with the key or algorithm suggested by the code.
5. Understand the payload and follow the data flow.
6. Extract the secret and verify the flag format.

See [WORKFLOW.md](WORKFLOW.md) for the full checklist used here.

## General workflow: blockchain challenges

1. Read `Setup.sol` first - `isSolved()` tells you the real goal.
2. Map the contract state and storage layout.
3. Identify access-control checks and find a legal way to satisfy them.
4. Look for compiler or logic bugs in state-changing functions.
5. Deploy a small exploit contract from the player address.
6. Call the exploit, verify `isSolved() == true`, then claim the flag on the platform.

## Security note

Never commit real credentials:

- RPC URLs containing instance tokens
- Private keys or mnemonics
- GitHub personal access tokens
- Session cookies

Use placeholders such as `<RPC_URL>`, `<PRIVATE_KEY>`, and `<SETUP_ADDRESS>` in writeups, exactly as done in the blockchain writeup.

## Extra workflows (Shellmates challenges)

The four Shellmates writeups include their own detailed walkthroughs. Quick summary:

- **Forensics:** read the handoff → pin the incident minute → find the out-of-policy
  destination → recover deleted files (`fls`/`icat`/raw carving) → decrypt TLS with
  the recovered key log → correlate proxy/orchestrator/warehouse logs.
- **Crypto / lattices:** spot `x_i = a·b_i + small_i` → build the ACD lattice →
  LLL → recover `a` → verify all remainders are small → decode bytes.
- **Pwn / seccomp:** read the filter exactly → find the ABI/number it forgot to
  check → write minimal assembly in that ABI → test locally → send remotely.
- **Web / sessions:** decode the session cookie → look for reused secrets → forge a
  signed session → find the deserialization/eval sink → make the sink reflect data.

Each writeup uses simple analogies so a beginner can follow along.
