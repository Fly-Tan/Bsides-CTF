# Edge_echo - Writeup

## Challenge description

> A strange module has started speaking through Microsoft Edge. Find out what it says.
>
> Author: H4ds
>
> File: `edge_echo.exe`

Points: 500

## Files

- `edge_echo.exe` - a 30,208-byte Windows executable.

The analysis scripts used are in `scripts/edge_echo/`.

## Tools used

- `objdump` - to inspect the PE headers and disassemble code.
- `strings` - to look for readable text.
- Python - to decrypt blobs and implement RC4.

## Step-by-step solution

### Step 1: Identify the file

The first two bytes of the file are `4D 5A`, which is `MZ` in ASCII.
That means this is a Windows PE executable.

We used:

```bash
objdump -x edge_echo.exe
```

Important details:

- Architecture: x86-64
- Entry point: `0x140001020`
- Sections: `.text`, `.rdata`, `.pdata`, `.xdata`, `.idata`, `.rsrc`

### Step 2: Look at the imports

The import table contained:

- `OpenProcess`
- `VirtualAllocEx`
- `WriteProcessMemory`
- `CreateRemoteThread`
- `CreateToolhelp32Snapshot`
- `Process32First`, `Process32Next`
- `VirtualProtectEx`
- `WaitForSingleObject`

This is a classic **process injection** pattern: find another process, allocate memory inside it, write code there, and run it.

The code also contained the string `msedge.exe`, so the target was Microsoft Edge.

### Step 3: Find the hidden payload

The main function allocated `0x51e0` bytes with `HeapAlloc`, then ran a loop that XORed `0x51e0` bytes from `.rdata` at RVA `0x2030` with a 16-byte key made of the character `r` (`0x72`).

Right before the encrypted blob, at RVA `0x2020`, there was a small header:

```text
45 45 50 33  e0 51 00 00  54 02 00 00  72 00 00 00
```

Read little-endian, this says:

```text
magic = "EEP3"
size  = 0x51e0
entry = 0x254
xor key = 0x72
```

Think of it like a locked box with a label telling you the box size, where the door is, and which key opens it.

### Step 4: Decrypt the payload

We wrote a Python script to XOR every byte of the blob with `0x72` and save the result as `shellcode.bin`.

The decrypted blob was real x86-64 shellcode. It resolved Windows API functions by CRC32 hashes, hooked `send` and `WSASend`, and watched for HTTP POST traffic.

### Step 5: Find the inner secret

Inside the shellcode, at offset `0x51a0`, there was another small structure:

```text
"EEC1" | 13 | 33 | 0x3a7444c3 | 46 encrypted bytes
```

Meaning:

- Key length: 13 bytes
- Ciphertext length: 33 bytes
- PRNG seed: `0x3a7444c3`
- 46 bytes of encrypted data follow

The shellcode used an xorshift PRNG and a byte transform:

```text
state ^= state << 13
state ^= state >> 17
state ^= state << 5

out[i] = ((ror8(cipher[i], 3) - i) ^ (state & 0xff)) & 0xff
```

Applying this to the 46 bytes gave:

- 13-byte key: `3dg3_3ch0_k3y`
- 33-byte ciphertext: `722fd668975de4cd80b04fbff2b4e3ddb3de0b4c3560af936fe0ff0f208bfae075`

### Step 6: RC4 decrypt

The shellcode mentioned `POST rc4_key:` and `POST rc4_flag:`, so the 33 bytes were RC4-encrypted with the 13-byte key.

A standard RC4 implementation produced:

```text
shellmates{3dg3_3ch03s_p0st_1337}
```

## Flag

```text
shellmates{3dg3_3ch03s_p0st_1337}
```

## Kid-friendly explanation

Imagine the program is a robot that:

1. Looks for the Edge browser.
2. Sends a locked letter into it.
3. The letter has a label: "this letter is 0x51e0 bytes long, use the letter r as the key".
4. Unlocking the letter with `r` reveals a second locked letter.
5. That second letter has a little math machine (a PRNG) and a secret key.
6. Running the math machine gives a key and an encrypted message.
7. Using the RC4 decoder with that key reveals the flag.

## Complete workflow to solve it

1. Run `objdump -x edge_echo.exe` and note the imports.
2. Notice the process-injection imports and the `msedge.exe` string.
3. Find the XOR loop in the disassembly at `0x14000105a`.
4. Read the key `0x72` from `.rdata` at `0x140002000`.
5. XOR-decrypt `0x51e0` bytes from `0x140002030`.
6. Disassemble the decrypted shellcode.
7. Find the `EEC1` structure at offset `0x51a0`.
8. Reimplement the xorshift decoder.
9. Extract `3dg3_3ch0_k3y` and the 33-byte ciphertext.
10. RC4-decrypt the ciphertext with the key.
11. Submit the flag.

## Scripts

See `scripts/edge_echo/`:

- `decrypt.py` - parses the PE and XOR-decrypts the shellcode.
- `decode.py` - implements the xorshift byte transform.
- `rc4.py` - implements RC4 and decrypts the flag.
