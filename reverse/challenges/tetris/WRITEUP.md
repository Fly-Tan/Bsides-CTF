# tetris — full writeup

## Challenge description

> easy challenge find the best way to solve it ;)

Provided file: `files/challenge.elf` — a stripped 64-bit PIE ELF (207,144 bytes).

The binary takes a replay file:

```bash
./challenge.elf --replay FILE
```

The replay is exactly 30 lines, each `piece_index rotation x`. A wrong replay prints
`Replay rejected: the run does not match the target.` The correct one prints `flag=...`.

## Tools used

- `file`, `readelf` — identify the binary
- radare2 (`r2`) — disassembly of the main validation routine
- GDB — dump the embedded checkpoint blob and the fixed piece sequence from VM memory
- Python 3 — parse the blob, build a Tetris simulator, and search replays

## Step 1 — Map the binary

`file` shows a stripped PIE. Running it with a 30-line replay shows it simulates a
game of Tetris and then validates the final run against something embedded.

Disassembly of the entry path (main) shows the important call:

```asm
0x4927  call fcn.0x14150      ; replay validation
0x492c  test al, al
0x492e  je 0x4b39              ; reject if validation fails
0x4941  call fcn.0x101f0
0x4946  cmp byte [var_c0h], 0
0x494e  je 0x4c1d
...
0x4bb8  lea rsi, str.flag_s_n  ; "flag=%s\n"
```

So `fcn.0x14150` is the validator. On success it fills a string that is printed as
`flag=%s`.

## Step 2 — Build an oracle by patching the reject branch

To observe the game state for *arbitrary* replays (not just correct ones), patch the
two `je` instructions at file offsets corresponding to `0x492e` and `0x494e` into
NOPs. The patched binary (`oracle.elf`) always prints `pieces/score/lines_total/combo`
and the final board:

```
TETRIS headless replay
pieces=10 score=0 lines_total=0 combo=0
board:
..........
..#.......
###.......
```

Further variants `oracleK.elf` patch the comparing immediate `cmp ebx, 0x1e` at file
offset `0x1432b` from `0x1e` (30) to `k`, so the replay loop stops after `k` pieces.
This gives a per-piece oracle of the exact board state.

## Step 3 — Dump the embedded checkpoint blob

`fcn.0x14f30` validates an embedded blob. It checks a qword magic:

```python
0x9e0632f13c1e3941 ^ 0x9e3779b97f4a7c15 == 0x314b4843544554
```

which is ASCII `TETCHK1\0`. A GDB breakpoint at this function dumps a 272-byte
(`0x110`) structure, saved as `checkpoint.bin`. Decoded fields:

| Offset | Field | Value |
|--------|-------|-------|
| `0x00` | magic | `TETCHK1\0` |
| `0x08` | version | 2 |
| `0x0c` | seed | `0x1ceb00da` |
| `0x10` | field10 | `0x5eed1234` |
| `0x14` | target_score | 850 |
| `0x18` | pieces | 30 |
| `0x1c` | ncheck | 3 |
| `0x20`–`0x80` | encrypted flag data | 96 bytes |
| `0x80`, `0xa8`, `0xd0` | 3 target boards | 20 × u16 rows each |
| `0xf8` | checkpoint scores | 350, 550, 850 |
| `0x104` | lines totals | 3, 5, 8 |
| `0x10a` | combos | 2, 0, 0 |

So the validator checks three checkpoints (after 10, 20 and 30 pieces):

- k=10 → score 350, lines 3, combo 2
- k=20 → score 550, lines 5, combo 0
- k=30 → score 850, lines 8, combo 0

Target board for checkpoint 1 (after 10 pieces), from the u16 rows at `0x80`:

```
17 ...#......
18 .#.#....##
19 .###...#.#
```

## Step 4 — Recover the fixed piece sequence

`piece_index` in a replay is just the sequential action number (0..29); the actual
tetromino type for each step is fixed. A GDB dump of VM memory at VM base + `0x4c291`
gives the type sequence:

```python
TYPES = [
    0,1,5,3,4,6,2,3,0,6,   # pieces 0-9
    2,5,4,1,6,2,5,4,0,3,   # pieces 10-19
    1,5,2,4,3,1,6,0,3,0    # pieces 20-29
]
```

Only `rotation` and `x` need to be solved for each of the 30 actions.

## Step 5 — Recover the tetromino masks

GDB dumps of the mask table give the four cells of each type in each rotation. The
key detail (see Step 6) is that row 0 of a mask is the **top** of the piece.

```
type 0: rot0/2 (0,0)(0,1)(0,2)(0,3); rot1/3 (0,0)(1,0)(2,0)(3,0)
type 1: square, all rotations
type 2: T
type 3/4: S/Z variants
type 5/6: J/L variants
```

The full extracted table is stored in `solution/masks.json`.

## Step 6 — Build an accurate simulator

A naive drop calculation (`br = bottom - r`) reproduces the binary only for pieces
that are single-row tall. Comparing against the per-piece oracle showed the binary
treats mask row 0 as the **top** row, so the correct drop is:

```python
maxr = max(r for r, c in cells)
for bottom in range(H-1, maxr-1, -1):
    br = bottom - maxr + r          # r=0 -> top, r=maxr -> bottom
    ...
```

With this fix, the Python simulator matches `oracleK.elf` board-for-board for every
piece of a test replay (verified for all 10 first pieces). Helper scripts are in
`solution/`.

## Step 7 — Scoring

Empirical probes with `oracle.elf` establish:

- 1 line cleared in a placement = 100 points
- 2 lines in one placement = 200 points
- combo multipliers add bonuses (the first checkpoint's 350 = 3 lines + combo)

## Step 8 — Search for the exact replay

The search is split at the three checkpoints. For each segment a depth-first search
enumerates the 4 rotations × 10 x-positions per piece, uses the in-memory simulator
for speed, and prunes states whose board/score/line/combo cannot match the checkpoint.
The slow alternative queries `oracleK.elf` directly via subprocess.

> **Status:** the search for the exact 10/20/30-piece replays is still in progress.
> The strongest result so far is a 10-piece replay reaching 200 points / 2 lines;
> no replay has yet reproduced the checkpoint-1 board exactly, so the flag has not
> been recovered. The 96-byte blob at `checkpoint.bin[0x20:0x80]` is the encrypted
> flag data and is only decrypted by the binary after a fully correct replay.

## Files in this folder

- `DESCRIPTION.md` — the challenge description
- `WRITEUP.md` — this analysis
- `files/challenge.elf` — the provided binary
- `solution/` — reversing artifacts (checkpoint dump, masks, simulators, search scripts)
