# 01 - LastMission

## Challenge description

> One last job, Rockey. The crew made the ferry. Find the flag in the dockside photo.
>
> On an x86-64 Linux desktop, make the AppImage executable and launch it. For the bench copy, run it with `--appimage-extract`. Inside, the technician packed `usr/bin/LastMission` with stock UPX and kept the function names.
>
> Author: t4k1

The README inside the AppImage says:

> Record six actions first. Then recover the frame.

The program is a tiny "video recorder" with three cameras, a rewind key, and an infrared light. If the six actions are in the right order, it decrypts a photo. The flag is written on that photo.

## Files

| File | Size | What it is |
|------|------|------------|
| `LastMission-x86_64.AppImage` | 34,245,112 bytes | The challenge app |
| `usr/bin/LastMission` | 24,896 bytes | UPX-packed Linux ELF inside the AppImage |
| `usr/bin/LastMission.unpacked` | 66,624 bytes | ELF after `upx -d` |
| `usr/bin/evidence.enc` | 1,581,741 bytes | Encrypted PNG |
| `recovered.png` | 1,581,709 bytes | Decrypted PNG containing the flag |

## Tools used

- 7-Zip 26.03
- UPX 5.3.1
- `objdump`, `readelf`, `nm`, `strings`
- Python 3.13 with `cryptography`

## Step-by-step solution

### Step 1: Open the AppImage like a box

A Linux AppImage is a small launcher plus a compressed filesystem. On Windows, 7-Zip can read that filesystem directly.

```bash
7z.exe l LastMission-x86_64.AppImage
7z.exe x -y -oextracted LastMission-x86_64.AppImage
```

Inside we find:

```text
usr/bin/LastMission
usr/bin/dock.png
usr/bin/evidence.enc
README.txt
```

`README.txt` confirms the important hint: the binary is packed with UPX and the function names were kept.

### Step 2: Unpack the UPX layer

UPX is like a suitcase that squeezes a program smaller. We can reverse it:

```bash
upx.exe -d -o extracted/usr/bin/LastMission.unpacked extracted/usr/bin/LastMission
```

Output:

```text
66624 <- 24896   37.37%   linux/amd64   LastMission.unpacked
```

Now the symbols are readable.

### Step 3: Read the function names

```bash
nm -C --defined-only LastMission.unpacked
```

Interesting functions:

```text
check_recovery_order
decrypt_frame
recover
record
recorder_action
from_key
```

This is a huge hint. We should look at `check_recovery_order` first.

### Step 4: Understand the six-action checklist

Disassembling `check_recovery_order` shows it reads a table called `recovery_tape` at address `0xa8f0`.

Bytes of the table:

```text
04 11 ff 13 06 30 07 20 00 12 05 20 01 30 03 12 ff 00 ...
```

The check works like this:

1. Start in state `4`.
2. In state `s`, the expected action is `tape[2*s + 1]`.
3. The next state is `tape[2*s + 2]`.
4. After six actions, the next state must be `0xff` (finished).

Following the table by hand:

| State | Expected byte | Next state |
|-------|---------------|------------|
| 4 | `0x12` | 5 |
| 5 | `0x20` | 1 |
| 1 | `0x13` | 6 |
| 6 | `0x30` | 3 |
| 3 | `0x20` | 0 |
| 0 | `0x11` | `0xff` = done |

So the six secret bytes are:

```text
12 20 13 30 20 11
```

### Step 5: Turn secret bytes into key presses

The `from_key` function maps keyboard keys to action bytes:

- `1` -> `0x11`
- `2` -> `0x12`
- `3` -> `0x13`
- `R` -> `0x20` (rewind)
- `L` -> `0x30` (infrared)

Therefore the required sequence is:

```text
2  R  3  L  R  1
```

### Step 6: Understand `decrypt_frame`

The `decrypt_frame` function:

1. Opens `evidence.enc`.
2. Checks the magic `D4F1`.
3. Computes `SHA256` over the six action bytes.
4. Uses the first 16 bytes as an AES-128 key.
5. Uses bytes 4..15 of the file as the IV.
6. Uses bytes 16..31 as the GCM authentication tag.
7. Decrypts everything from byte 32 onward.

Gotcha: OpenSSL's AES-GCM default IV length is **12 bytes**, even though the file layout has 16 bytes reserved before the ciphertext. The IV is `data[4:16]`, not `data[4:20]`.

### Step 7: Decrypt with Python

```python
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

data = open("evidence.enc", "rb").read()
sequence = bytes([0x12, 0x20, 0x13, 0x30, 0x20, 0x11])
key = hashlib.sha256(sequence).digest()[:16]
iv = data[4:16]
tag = data[16:32]
ct = data[32:]

photo = AESGCM(key).decrypt(iv, ct + tag, None)
open("recovered.png", "wb").write(photo)
```

The result starts with `89 50 4e 47`, the PNG magic, so the decryption worked.

### Step 8: Read the photo

The recovered photo shows a ferry and the text:

```text
shellmates{th3_l4st_fr4m3_n3v3r_l13s}
```

## Flag

```text
shellmates{th3_l4st_fr4m3_n3v3r_l13s}
```

## Explanation for a kid

Imagine the program is a toy safe with three number wheels, a rewind button, and a light button. It will only open if you press exactly six buttons in a secret order.

The computer hid that order in a little table. We read the table like a choose-your-own-adventure book: start at page 4, page 4 says press `2` and go to page 5, page 5 says press `R` and go to page 1, and so on until the last page says "done".

Those six button presses are also the password for a locked picture. The program makes the password by turning the buttons into a fingerprint (SHA-256) and using it to unlock an encrypted PNG. Inside the PNG is the flag.

The tricky part: the lock expects a 12-byte IV, not 16. Using 16 bytes makes the lock say "wrong password" even with the right password.
