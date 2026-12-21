# tetris

- **Category:** Rev
- **Points:** 250
- **Solves:** 357
- **Challenge ID:** 28
- **Author:** `sh4rk`
- **CTFd URL:** https://backdoor.infoseciitr.in/challenges/28

## Description

> easy challenge find the best way to solve it ;)

## Provided files

- [`files/challenge.elf`](files/challenge.elf) — 207,144 bytes, stripped 64-bit PIE ELF.

## Running the binary

The program accepts a replay file of exactly 30 actions:

```bash
./challenge.elf --replay FILE
```

Each line of the replay has the form:

```
piece_index rotation x
```

A wrong replay prints:

```
Replay rejected: the run does not match the target.
```

The correct replay makes the program print:

```
flag=...
```

> The full reverse-engineering analysis and solve are in [WRITEUP.md](WRITEUP.md).

> Reference: https://marouanemess.github.io/ctf-writeups/categories/rev.html
