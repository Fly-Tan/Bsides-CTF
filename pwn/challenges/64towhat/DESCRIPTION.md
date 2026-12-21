# 64ToWhat

**Category:** Pwn / shellcode / seccomp  
**Points:** 500  
**Author:** t4k1

> One shellcode to rule them all.  
> The flag is in `flag.txt`.  
>  
> Connection: `ncat --ssl-verify 1l6aksylw271jxoscga0lq-pwn-64towhat.instances.bsides.shellmates.club 443`  
> Revert available in 4:55  
> Instance expires in 29:55

## Provided files

- [`files/main.c`](files/main.c) — the challenge source

The program maps a page at `0x40404000`, reads **40 bytes** of shellcode from
stdin, installs a seccomp filter that blocks dangerous x86-64 syscalls, then
executes the shellcode.

## Solution

Solved — see [WRITEUP.md](WRITEUP.md), [`solution/sc.s`](solution/sc.s) and
[`solution/solve.py`](solution/solve.py). The bypass uses 32-bit `int 0x80`
syscalls, whose numbers are absent from the 64-bit deny-list.
