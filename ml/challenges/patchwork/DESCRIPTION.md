# Patchwork

**Category:** ML / Privacy  
**Flag:** `shellmates{gr4d13nts_n3v3r_f0rg3t}`

Ten clients each trained a LeNet-style model on one private 32×32 image patch
and sent back only their gradient. Reconstruct each private image from its
gradient using **iDLG (Deep Leakage from Gradients)**, then assemble the patches
into a picture that spells the flag.

## Provided files

- [`files/client.py`](files/client.py) — the model and local update code
- [`files/BRIEF.md`](files/BRIEF.md) — the challenge brief

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/recover_all.py`](solution/recover_all.py).
