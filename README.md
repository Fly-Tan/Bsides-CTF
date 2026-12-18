# Bsides-CTF Writeups

Beginner-friendly writeups for the challenges solved during the BSides Algiers 2026 session.

## Solved challenges

| Challenge | Category | Flag | Writeup |
| --- | --- | --- | --- |
| Edge_echo | Reverse engineering / malware analysis | `shellmates{3dg3_3ch03s_p0st_1337}` | [writeups/Edge_echo.md](writeups/Edge_echo.md) |
| The Casbah Wraith | Blockchain / Solidity | Revealed by the CTF platform after solve | [writeups/The_Casbah_Wraith.md](writeups/The_Casbah_Wraith.md) |

`Dead Air` (network steganography) was analyzed but not solved, so it is not presented as a solved writeup.

## Repository layout

```text
writeups/
├── Edge_echo.md
└── The_Casbah_Wraith.md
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
```

## General workflow: reverse engineering

1. **Identify the file type.** Check the magic bytes (`MZ` means a Windows PE executable).
2. **Look at imports.** Imports tell you what the program can do: open processes, write memory, create threads, etc.
3. **Find hidden data.** Look at sections such as `.rdata` for encrypted blobs.
4. **Decrypt the blob.** Use simple XOR or the algorithm suggested by the code.
5. **Understand the payload.** Disassemble the decrypted code and follow the data flow.
6. **Extract the secret.** Usually a key and ciphertext are present; decrypt them.
7. **Verify the flag.** Check that the result has the expected flag format.

## General workflow: blockchain challenges

1. Read `Setup.sol` first — `isSolved()` tells you the real goal.
2. Map the contract state and storage layout.
3. Identify the access-control checks and find a legal way to satisfy them.
4. Look for compiler or logic bugs in state-changing functions.
5. Deploy a small exploit contract from the player address.
6. Call the exploit, verify `isSolved() == true`, then claim the flag on the platform.

Each writeup explains the steps with analogies so a beginner can follow along.

## Security note

Never commit real credentials:

- RPC URLs containing instance tokens
- Private keys or mnemonics
- GitHub personal access tokens
- Session cookies

Use placeholders such as `<RPC_URL>`, `<PRIVATE_KEY>`, and `<SETUP_ADDRESS>` in writeups, exactly as done in the blockchain writeup.
