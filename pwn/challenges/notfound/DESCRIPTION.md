# NotFound

| Field | Value |
|---|---|
| Category | pwn |
| Points | 500 |
| Difficulty | Hard |
| Event | BSides Algiers 2k26 |
| Author | unknown |
| Status | solved |
| Flag | `shellmates{m1r4g3_l1bc_sp0tt3d_by_1ts_l4st_n1bbl3s}` |

**Tags:** ret2dlresolve, canary, rop, bss pivot

## Description

The theme is clear: no libc is provided and the service doesn't leak one. So there's no classic ret2libc with system and "/bin/sh" at known addresses. The intended path is ret2dlresolve: let the dynamic linker (ld.so) resolve…

## Source

- Writeup: https://marouanemess.github.io/ctf-writeups/writeups/notfound.html
- Index: https://marouanemess.github.io/ctf-writeups/index.html#writeups
