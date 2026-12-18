# Bsides CTF - Solved Writeups

This repository contains beginner-friendly writeups for the Bsides CTF reversing challenges that were solved during this session.

Each writeup explains:

- what the challenge asks for
- which files are involved
- the full step-by-step solve
- why each step works, in plain language
- the final flag

A general solve workflow is in [WORKFLOW.md](WORKFLOW.md).

## Solved challenges

| # | Challenge | Category | Points | Flag | Main trick |
|---|-----------|----------|--------|------|------------|
| 1 | LastMission | reversing / warmup | 50 | `shellmates{th3_l4st_fr4m3_n3v3r_l13s}` | UPX-packed binary, action state machine, AES-GCM key from action sequence |
| 2 | CodeCracker | reversing / warmup | 50 | `shellmates{w3lc0m3_t0_th3_cr3w_r00k13}` | Electron `app.asar`, XOR flag with repeating 3-digit code |
| 3 | TrickyTricks | reversing | 500 | `shellmates{4n07h3r_7r1ck_up_my_sl33v3}` | Encrypted `.tricky` section, anti-debugging, RC4 key from OS name |

## Writeups

- [01 - LastMission](writeups/01-LastMission.md)
- [02 - CodeCracker](writeups/02-CodeCracker.md)
- [03 - TrickyTricks](writeups/03-TrickyTricks.md)

## Files referenced

The original challenge files were provided by the CTF and are not stored in this repository. Their names, sizes, and where they appeared are listed inside each writeup. Recovered/decrypted outputs are described there as well.

## Tools used

- 7-Zip 26.03 (extracting AppImage SquashFS and ASAR inspection)
- UPX 5.3.1 (unpacking the UPX-compressed ELF)
- GNU `objdump`, `readelf`, `nm`, `strings`
- Python 3.13 with `cryptography` and `hashlib`
- Windows + Git Bash; no Linux VM was required for static analysis
