# Bsides-CTF Writeups

This repository contains beginner-friendly writeups for the challenges that were solved during the session.

## Solved challenges

| Challenge | Category | Flag |
|---|---|---|
| Edge_echo | Reverse engineering / malware analysis | `shellmates{3dg3_3ch03s_p0st_1337}` |

`Dead Air` (network steganography) was analyzed but not solved, so it is not presented as a solved writeup.

## What is in this repo

- `writeups/Edge_echo.md` - full step-by-step explanation of the solved challenge.
- `scripts/edge_echo/` - the small Python scripts used to decrypt and analyze the sample.

## General workflow used for reverse-engineering challenges

1. **Identify the file type.** Check the magic bytes (`MZ` means a Windows PE executable).
2. **Look at imports.** Imports tell you what the program is able to do (open processes, write memory, create threads, etc.).
3. **Find hidden data.** Look at sections such as `.rdata` for encrypted blobs.
4. **Decrypt the blob.** Use simple XOR or the algorithm suggested by the code.
5. **Understand the payload.** Disassemble the decrypted code and follow the data flow.
6. **Extract the secret.** Usually a key and ciphertext are present; decrypt them.
7. **Verify the flag.** Check that the result has the expected flag format.

Each writeup explains these steps with analogies so that a beginner can follow along.
