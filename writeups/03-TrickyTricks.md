# 03 - TrickyTricks

## Challenge description

> This binary encrypts my gamingpad. Can you reveal what it really does?
>
> Author: H4ds

You get a Linux ELF and a 38-byte file called `flag.enc`. The binary asks you to type some text, then writes an encrypted version of it to `flag.enc`.

The title says "TrickyTricks": there are several layers of hiding and anti-debugging. The word "gamingpad" is the clue that unlocks the last step.

## Files

| File | Size | What it is |
|------|------|------------|
| `TrickyTricks` | 26,840 bytes | Stripped x86-64 PIE ELF |
| `flag.enc` | 38 bytes | Encrypted flag |
| `TrickyTricks.dec` | 26,840 bytes | Same ELF with the `.tricky` section decrypted statically |
| `tricky_dec.asm` | - | Disassembly of the decrypted section |

## Tools used

- `readelf`, `objdump`, `strings`, `nm`
- Python 3.13 (`hashlib`)
- A text editor

## Step-by-step solution

### Step 1: Identify the file

```bash
readelf -h TrickyTricks
```

It is an ELF64 PIE. `readelf -S` shows something unusual:

```text
[17] tricky PROGBITS 00000000000035c4 000035c4 0000000000000a9d AX
```

A custom executable section named `tricky`. Its bytes look like random garbage when disassembled directly, which means it is encrypted or obfuscated.

### Step 2: Find the decryptor

`strings` and the imported functions reveal `fork`, `ptrace`, `socketpair`, `waitpid`, `raise`, `prctl`, `mprotect`, `getline`, `fopen`, `fwrite`, `malloc`, and `realloc`.

The entry point calls a function at `0x2620`, which calls `0x3110` with the address `0x3903`.

Inside `0x3110` we see the anti-debug setup:

- `socketpair()`
- `fork()`
- child: `prctl(PR_SET_TRACEME)`, `getppid()`, `ptrace(PTRACE_TRACEME)`, `raise(SIGSTOP)`
- parent: `waitpid`, `ptrace` register reads, socket heartbeats, and `/proc` `TracerPid` checks

This is meant to scare people away from debuggers. We do not need a debugger.

Before the child calls the real function at `0x3903`, it calls `0x3500`.

### Step 3: Reverse the `.tricky` decryptor

Function `0x3500`:

1. Checks a magic value at `0x7010`: `0xc0ffee00d15ea5ed`.
2. Calls `mprotect` to make the `.tricky` section writable and executable.
3. Runs this loop over the whole section:

```c
for (i = 0; i < 0xa9d; i++)
    tricky[i] ^= (key[i & 0xf] + i) & 0xff;
```

The 16-byte key is at `0x5200`:

```text
9e 37 79 b9 7f 15 2c 81 4a d0 6e 28 af 1c 63 b5
```

These are bytes of the golden-ratio constant. After the loop, it restores read/execute permissions and clears the magic.

We can do the same statically in Python:

```python
b = bytearray(open("TrickyTricks", "rb").read())
key = b[0x5200:0x5210]
start, end = 0x35c4, 0x4061
for i in range(start, end):
    b[i] ^= (key[(i - start) & 0xf] + (i - start)) & 0xff
open("TrickyTricks.dec", "wb").write(b)
```

Now `objdump -d -M intel --start-address=0x35c4 --stop-address=0x4061 TrickyTricks.dec` produces real instructions.

### Step 4: Decode the hidden messages

Many strings are XOR-obfuscated with a function at `0x34e4`. Using the keys from the disassembly:

| Address | Key | Decoded string |
|---------|-----|----------------|
| `0x5068` | `0x3d` | `Enter text: ` |
| `0x50b8` | `0x91` | `NAME` |
| `0x50c0` | `0x6b` | `/etc/os-release` |
| `0x5038` | `0x2e` | `flag.enc` |
| `0x5040` | `0x71` | `Encrypted text written to flag.enc` |
| `0x5020` | `0x49` | `challenge failed` |

So the program asks for text, then does something with `/etc/os-release`.

### Step 5: Understand the real flow

The decrypted function at `0x35c4` does this:

1. Print `Enter text: `.
2. Read a line from stdin with `getline`.
3. Validate UTF-8 and strip the newline.
4. Read `/etc/os-release` and parse the value of `NAME=`.
5. Hash that OS name with a 32-byte hash function at `0x3c39`.
6. Encrypt the line you typed with RC4 using that hash as the key.
7. Write the result to `flag.enc`.

The hash function at `0x3c39` looks scary, but its constants are just obfuscated SHA-256:

- bytes at `0x51e0` XOR `0x5a` are the standard SHA-256 IV
- bytes at `0x50e0` XOR `0xa5` are the standard SHA-256 K constants

So:

```text
key = SHA256(OS_NAME)
```

The RC4 implementation at `0x3f6a` is the standard key-scheduling and pseudo-random generator algorithm.

### Step 6: Guess the OS name from the hint

The description says "gamingpad". That points to a gaming-focused Linux distribution. The common one is **Bazzite**.

Try it:

```text
NAME = "Bazzite"
SHA256("Bazzite") = e56d9ba4f5551d07412cad70537c2cd696f3ac5949643828e2b70fae4633e0b2
```

(We also found it by brute forcing an English wordlist and checking which decrypted text starts with `shellmates{`.)

### Step 7: Decrypt `flag.enc`

```python
import hashlib

ct = open("flag.enc", "rb").read()
key = hashlib.sha256(b"Bazzite").digest()

S = list(range(256))
j = 0
for i in range(256):
    j = (j + S[i] + key[i % len(key)]) & 0xff
    S[i], S[j] = S[j], S[i]

i = j = 0
out = bytearray()
for c in ct:
    i = (i + 1) & 0xff
    j = (j + S[i]) & 0xff
    S[i], S[j] = S[j], S[i]
    out.append(c ^ S[(S[i] + S[j]) & 0xff])

print(out.decode())
```

Output:

```text
shellmates{4n07h3r_7r1ck_up_my_sl33v3}
```

## Flag

```text
shellmates{4n07h3r_7r1ck_up_my_sl33v3}
```

## Explanation for a kid

The program hides its real instructions inside a locked drawer called `.tricky`. The key to that drawer is a repeating number pattern based on a famous math constant. Once we open the drawer, we can read what the program really does.

It turns out the program asks you for a message, then uses the **name of the computer's operating system** as the password for a secret code called RC4. That secret code scrambles your message and saves it in `flag.enc`.

The challenge says "gamingpad", which hints at a gaming version of Linux called Bazzite. So we use the word `Bazzite` as the OS name, turn it into a long number fingerprint (SHA-256), and unscramble the file. Out pops the flag.

All the `fork`, `ptrace`, and `/proc` tricks are like warning signs that say "do not look inside with a debugger". We simply read the file on paper and ignored the signs.
