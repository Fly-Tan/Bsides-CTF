# Complete workflow for solving these challenges

This is the repeatable process used for all three writeups. Think of it as a treasure-hunt checklist.

## 0. Read the challenge text first

Before touching any file, write down:

- what the challenge title is
- what files you were given
- any hint in the description (for example "UPX", "AppImage", "gamingpad", "electron")
- what format the answer should have (usually `shellmates{...}`)

Hints are often direct instructions. "reverse warmup ghidra upx" means: unpack with UPX and look at the code.

## 1. Identify the files

Use simple tools to find out what each file really is.

```bash
# On Windows with Git Bash / MSYS tools
file TrickyTricks
readelf -h TrickyTricks
readelf -S TrickyTricks
strings -a TrickyTricks | head -100
```

Look for:

- ELF header (`7f 45 4c 46`) => Linux executable
- `UEsDBB` or ZIP magic => zip-like archive
- `7z`, `SquashFS`, or AppImage magic => bundled app
- strange section names like `tricky` => likely custom code or hidden data

## 2. Open the container, do not guess

Many CTF files are boxes inside boxes.

### AppImage

An AppImage has a small Linux runtime at the front and a SquashFS filesystem after it.

On Windows, 7-Zip can open it directly:

```bash
"/c/Program Files/7-Zip/7z.exe" l CodeCracker.AppImage
"/c/Program Files/7-Zip/7z.exe" x -y -oextracted CodeCracker.AppImage
```

If the challenge says to run `--appimage-extract`, that is the Linux way. On Windows we can still read the same SquashFS with 7-Zip.

### Split files

If you get `part-00` and `part-01`, join them in order:

```bash
cat CodeCracker.part-00 CodeCracker.part-01 > CodeCracker.AppImage
```

### Electron `app.asar`

Electron apps keep JavaScript in `resources/app.asar`. It is a simple archive:

- first 4 bytes: `04 00 00 00`
- next 4 bytes: header size
- next 4 bytes: header string length
- header string: JSON listing files and offsets
- file data begins after the aligned header

A small Python script can list and extract all files from it.

### UPX

If `strings` shows UPX markers or the file is tiny but has normal symbols after unpacking:

```bash
upx.exe -d -o LastMission.unpacked LastMission
```

## 3. Look at the code, not just the strings

After unpacking/decontainerizing:

```bash
nm -C binary
readelf -sW binary
objdump -d -M intel binary > full.asm
```

Important ideas:

- Function names are clues. Names like `check_recovery_order` or `decrypt_frame` tell you exactly where to look.
- Constants in `.rodata` often hold tables, keys, or encoded messages.
- If a section is encrypted, there is almost always a small function that decrypts it at startup.

## 4. Decode obfuscated strings

A very common trick is `byte ^ key`. If you see a function like:

```c
out[i] = in[i] ^ key;
```

then find the encoded bytes and try the key from the disassembly.

Examples from these challenges:

- `0x5020 ^ 0x49` = `"challenge failed\n"`
- `0x5038 ^ 0x2e` = `"flag.enc"`
- `0x50c0 ^ 0x6b` = `"/etc/os-release"`
- `.tricky` section bytes XOR `(golden_constant[i % 16] + i)`

## 5. Turn the machine code into a tiny Python model

You do not need to become a Ghidra expert. For each challenge:

1. find the function that checks success or decrypts the flag
2. write down what data it uses
3. reimplement only that piece in Python

Examples:

- LastMission: state machine table + AES-GCM parameters
- CodeCracker: XOR with a 3-character key
- TrickyTricks: SHA-256 plus RC4

## 6. Handle common gotchas

### OpenSSL GCM IV length

In C, calling `EVP_DecryptInit_ex(ctx, EVP_aes_128_gcm(), NULL, key, iv)` without first setting the IV length uses the default **12-byte** IV, not 16. If the file layout looks like it has a 16-byte IV, check whether the last 4 bytes are actually the start of the tag.

### XOR keys repeat

If a flag is XORed with a short code like `"420"`, the key repeats: positions 0,3,6,... use `'4'`, positions 1,4,7,... use `'2'`, and so on. With a 3-digit code there are only 1000 possibilities, so brute force is trivial.

### Anti-debugging is usually decoration for static analysis

`fork`, `ptrace`, `raise`, `socketpair`, `/proc/self/status` checks are meant to stop people running a debugger. If you read the file statically, those tricks do not affect you. Note them, then move on.

## 7. Verify the answer

Always verify in at least one way:

- decrypted data starts with `shellmates{` and ends with `}`
- decrypted file has a valid magic (PNG starts with `89 50 4e 47`)
- re-encrypting the recovered flag gives the original ciphertext

## 8. Write the report

A good writeup has:

1. challenge description
2. list of files
3. tools
4. numbered steps with commands
5. explanation in simple words
6. the final flag

That is exactly the format used in the `writeups/` folder here.
