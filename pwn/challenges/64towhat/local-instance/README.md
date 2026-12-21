# 64ToWhat — local TCP service

Provider-hosted TCP service reproduced from the provided `main.c`. The live
instance used TLS (`ncat --ssl`); this local replica uses plain TCP on port
11443 so no certificate setup is needed.

## Run
```bash
docker compose up --build
```
Service: `localhost:11443`

## Verify
```bash
python3 local_solve.py
```
Expected flag: `shellmates{local_test_64towhat_flag}`.

## Important details
- Compile as **PIE** (`-fno-stack-protector`, no `-no-pie`). The challenge mmaps
  shellcode at the fixed address `0x40404000` with `MAP_FIXED`; a non-PIE binary
  is loaded at `0x400000` and its data segment overlaps that address, so the
  mmap clobbers the binary's own memory and the process dies before printing the
  flag. PIE keeps `0x40404000` free.
- The shellcode is mmapped at fixed address `0x40404000`.
- The original blocked 64-bit syscalls; the exploit uses 32-bit `int 0x80`
  syscalls (`open` + `sendfile`) that the seccomp filter does not block.
- `flag.txt` is in `/app`, the working directory of the challenge process.
- The exploit relies on 32-bit `int 0x80` compatibility syscalls. A few kernels
  are built without IA32 emulation; on those hosts the syscalls return `ENOSYS`
  and no flag is printed. The Docker image itself is correct; use a kernel with
  IA32 emulation (as the provider instance had) when replaying this exploit.
- `local_solve.py` uses `push 187; pop rax` instead of `mov al, 187` so the high
  byte of `eax` is cleared after `open()` returns a file descriptor.
