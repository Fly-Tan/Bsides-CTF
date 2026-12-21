# couch potato (343 pts) — Misc

> **Category:** Misc / Teletext + IR + HDMI-CEC
> **Author:** d3let3
> **Status:** solved, flag **not confirmed by the platform** (see "The flag" at the end)
> **Best candidate flag:** `flag{coffee_custard_cake_glazed_with_clotted_cream_and_berries}`

---

## 1. The challenge in plain English

Grandpa was zapping through **Teletext** during an ad break and saw the flag on
"the page with the hidden bit", but forgot which page it was. His grandson left
us three things from that evening:

1. a **logic-analyser capture** of the TV's **IR receiver** and the **HDMI-CEC**
   line (`living_room.sr`),
2. **section 7.3 of the TV service manual** (`remote_codes.txt`), which maps the
   remote's RC-5 command numbers to key names,
3. the **raw teletext stream** that was on air (`teletext.t42`).

So the job is: find out what Grandpa pressed, which page he landed on, and then
read the page — including the part a real TV never shows.

---

## 2. The files

```bash
$ unzip -l living_room.sr
  logic-1-1  4194304
  logic-1-2  4194304
  logic-1-3  3611392
  metadata         143
  version            1

$ cat metadata        # (after unzipping)
[device 1]
capturefile=logic-1
total probes=2
samplerate=100 kHz
probe1=IR
probe2=CEC
unitsize=1
```

So every byte of `logic-1-*` is **one sample of 10 µs**:

| bit | signal |
|-----|--------|
| bit 0 | IR receiver output (idle high, low = carrier burst) |
| bit 1 | HDMI-CEC (idle high) |

Total = 12 000 000 samples = **120 seconds**.

`remote_codes.txt` is the decoder ring:

```
System 0 (TV)                  System 2 (Teletext decoder)
 0-9  digits                    41  HOLD   (freeze page)
 16   VOLUME +                   43  SIZE   (double height)
 17   VOLUME -                   44  REVEAL (show concealed)
 32   PROGRAMME +                45  MIX
 33   PROGRAMME -                46  CANCEL
 60   TEXT
 55   RED     (Fastext)
 54   GREEN   (Fastext)
 50   YELLOW  (Fastext)
 52   CYAN    (Fastext)

Note 7.3.5: PROGRAMME and Fastext keys operate the TV as normal and
            are also forwarded to the active HDMI source via CEC
            <User Control Pressed>.
```

---

## 3. Step 1 — decode the remote (RC-5 on the IR channel)

### What RC-5 looks like

RC-5 is **biphase (Manchester)** code: every bit lasts **889 µs** and is made of
two 444 µs halves.

* logic **1** = space, then mark (carrier),
* logic **0** = mark, then space.

A frame is 14 bits: `S1 S2 T A4..A0 C5..C0`

* `S1 S2` = two start bits, always `1 1`,
* `T` = toggle bit (flips on every **new** press, so holding a key = identical
  frames repeated),
* 5 address bits (system: 0 = TV, 2 = teletext),
* 6 command bits.

Because the receiver output is active low, a "mark" is `0` in the capture.

### Timing quirk in this capture

The capture uses a **2× time base**: one half-bit measures ~88 samples
(880 µs) instead of 444 µs, and one bit measures ~240 samples. That is why the
frame is 28 half-bits (14 bits × 2) but lasts 23 ms instead of 12 ms.

Another subtlety: a frame can begin or end with a **space** half-bit, which
merges into the idle-high line and is invisible. So we prepend/append a `1`
half-bit when needed and accept the framing that gives valid Manchester pairs.

```python
# solution/ir_cec.py
for lead in ([], [1]):
    for trail in ([], [1]):
        seq = lead + halves + trail
        if len(seq) == 28 and all(pair in ((1, 0), (0, 1)) for pair in pairs(seq)):
            decode()
```

### Result

```
   3.001 s  system 0  cmd 16  VOL+
   5.201 s  system 0  cmd 16  VOL+
   8.001 s  system 0  cmd 32  PROG+
  12.001 s  system 0  cmd 60  TEXT
  13.001 s  system 0  cmd 54  GREEN
  14.101 s  system 0  cmd  5  5
  15.301 s  system 5  cmd  5  ?        <- glitch frame, ignore
  16.001 s  system 0  cmd  5  5
  17.201 s  system 0  cmd  2  2
  19.001 s  system 0  cmd 55  RED
  31.501 s  system 2  cmd 41  HOLD
  37.501 s  system 2  cmd 44  REVEAL
  45.501 s  system 2  cmd 44  REVEAL
  46.501 s  system 2  cmd 41  HOLD
  50.001 s  system 2  cmd 43  SIZE
  55.001 s  system 2  cmd 43  SIZE
  73.001 s  system 2  cmd 41  HOLD
  79.001 s  system 2  cmd 44  REVEAL
  87.001 s  system 2  cmd 44  REVEAL
  88.001 s  system 2  cmd 41  HOLD
 100.001 s  system 0  cmd 17  VOL-
```

Read as key presses (repeated frames = key held down):

```
TEXT  GREEN  5  5  2  RED  HOLD REVEAL REVEAL HOLD SIZE SIZE HOLD REVEAL REVEAL HOLD
```

That is: **TEXT** → teletext, **GREEN** (Fastext on the index page), then the
digits **552**, then **RED** (Fastext on page 552), then a lot of HOLD / REVEAL /
SIZE to freeze subpages and uncover the concealed layer.

---

## 4. Step 2 — decode HDMI-CEC (the OSD messages)

CEC is bit-banged: a start bit of **3.7 ms low**, then 2.4 ms per data bit
(`0` = 1.5 ms low + 0.9 ms high, `1` = 0.6 ms low + 1.8 ms high). Sampling 1 ms
into each bit recovers the bits; bytes are sent MSB-first.

Two quirks of this capture:

* each byte occupies **ten** bit slots (eight data bits + two padding bits),
* the last byte of a frame may be missing its two padding bits.

The frames we care about use opcode `0x64` = **`<Set OSD String>`**: the HDMI
source is drawing text on the TV screen.

```
  20.000 s  OSD '#1 21:05:00'
  21.000 s  OSD '#1 21:05:47'
  22.569 s  OSD '#2 PGCRC8 12'
  23.694 s  OSD '#2 PGCRC8 07'
  25.007 s  OSD '#3 21:04:29'
  26.060 s  OSD '#3 HIDDEN ROW'
```

Three notes, each with two lines:

| Note | Content | Meaning |
|------|---------|---------|
| `#1` | `21:05:00`, `21:05:47` | two broadcast timestamps (teletext header times) |
| `#2` | `PGCRC8 12`, `PGCRC8 07` | two CRC-8 checksums ("page CRC-8"?) |
| `#3` | `21:04:29`, `HIDDEN ROW` | at 21:04:29 look at the **hidden row** |

The CEC `0x44 <User Control Pressed>` frames at 9 s, 13 s, 19 s (`0x30`, `0x73`,
`0x72`) are just the TV forwarding PROG+/GREEN/RED to the source, as note 7.3.5
in the manual says. They confirm the same key sequence.

---

## 5. Step 3 — open the teletext stream

### `.t42` in one paragraph

A `.t42` file is a flat dump of **42-byte packets**. The first two bytes are a
**Hamming 8/4** encoded address (`magazine` 0–7 and `row` 0–25), the remaining 40
bytes are the row payload. Row 0 is the **page header**: page number, subpage
code, control bits, and the clock in the form `HH:MM/SS`. Rows 1–25 are the
displayed page, and row 27 is the **Fastext row** — a hidden row that the TV uses
for the four coloured buttons but never draws.

Decoding gives 18 pages:

```
100   1 subpage   GRANDTEXT - THE LATE SERVICE
101..106          NEWS 1/6 .. 6/6
200   1 subpage   WEATHER
300   6 subpages  SPORT 2/6
3C9  24 subpages  QUIZ ANSWERS
470   1 subpage   RECIPE: Grandpa's cocoa
4F0  24 subpages  QUIZ ANSWERS
552   1 subpage   LATE NIGHT QUIZ
555   1 subpage   YOUR STARS TONIGHT
5A1  24 subpages  QUIZ ANSWERS
600   9 subpages  TV TONIGHT
6B2  24 subpages  QUIZ ANSWERS
7E1  24 subpages  QUIZ ANSWERS
```

Page **100** is the index and page **552** is the quiz:

```
 1   LATE NIGHT QUIZ
 3   Q1: Main gas in Earth's air?
 5   Q2: Smallest prime number?
 7   Q3: Chemical symbol for tin?
 9   Q4: Capital city of Australia?
11   Q5: Year of the first moon landing?
13   Q6: Largest ocean on Earth?
22   Answers on the coloured buttons
24   Ans A    Ans B    Ans C    Ans D
```

Row 27 (the hidden Fastext row) of page 552 holds four page links:

```
552 -> RED 7E1, GREEN 5A1, YELLOW 6B2, CYAN 4F0
```

That is exactly what the CEC note `#3` meant: **at 21:04:29 the page on air was
552, and its hidden row (27) says RED → 7E1**. The IR sequence agrees: TEXT →
GREEN (3C9) → 5 5 2 → RED (7E1).

The five "QUIZ ANSWERS" pages (`3C9`, `4F0`, `5A1`, `6B2`, `7E1`) each have 24
subpages, and each subpage says:

```
 1   QUIZ ANSWERS          17/24
 3   Answer part:
 6   <hidden data>
23   Press REVEAL
```

---

## 6. Step 4 — the hidden bit: block-mosaic (sixel) text

Rows 6–14 of each answer subpage do **not** hold letters. They hold teletext
**block-mosaic characters** (`0x20–0x3F` and `0x60–0x7F`), each of which is a
2×3 pixel tile:

```
bit 0 -> (x=0,y=0)   bit 1 -> (x=1,y=0)
bit 2 -> (x=0,y=1)   bit 3 -> (x=1,y=1)
bit 4 -> (x=0,y=2)   bit 5 -> (x=1,y=2)
```

So 40 characters × 2 pixels = **80 pixels wide**, and three teletext rows =
**9 scanlines high**. Text is drawn 5×7 pixels, one character every **6** pixels,
12 characters per 9-scanline band, three bands (rows 6–8, 9–11, 12–14) = 36
characters per subpage.

```python
def bitmap(rows, first_row):          # 80 x 9 pixels
    ...
def decode_sixel(rows):               # 3 bands x 12 glyphs
    ...
```

Rendering the bitmap (or matching each 5×7 glyph against a small font table)
turns the noise into readable text. Example, page `7E1` subpage 35:

```
flag{coffee_custard_cake_glazed
```

Every one of the 96 mosaic subpages yields one fragment: either a **head**
(`flag{...`) or a **tail** (`_with_...}`), and every fragment is a plausible
cake name, so you cannot just pick the one that looks right. There are 48 heads
and 48 tails, spread over the five answer pages.

A few subpages are not mosaic at all — they hold **concealed plaintext**
(`0x18` = conceal attribute, revealed by the REVEAL key):

```
7E1/16  flag{coconut_marble_gateau}
7E1/18  flag{lemon_marble_gateau}
7E1/19  flag{ginger_cheese_gateau}
7E1/33  flag{toffee_fudge_pudding}
555/0   flag{coffee_velvet_muffin}   ("Lucky code")
```

Those are decoys: they are complete flags, but nothing ties them to a check.

---

## 7. Step 5 — picking the right head and tail

96 fragments, 96 possible heads and tails. The only information that picks a
pair is the CEC note `#2`:

```
#2 PGCRC8 12
#2 PGCRC8 07
```

**CRC-8** with the usual teletext/ATM polynomial `0x07`, init `0x00`
(CRC-8/SMBUS) over the ASCII of each fragment:

```python
def crc8(s):
    c = 0
    for b in s.encode():
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c
```

Scanning all 96 fragments, exactly one matches each value:

| Subpage | CRC-8 | Text |
|---------|-------|------|
| `7E1/35` | **0x12** | `flag{coffee_custard_cake_glazed` |
| `4F0/21` | **0x07** | `_with_clotted_cream_and_berries}` |

Neighbouring decoys do **not** match:

| Text | CRC-8 |
|------|-------|
| `_with_clotted_cream_and_almonds}` | 0xc6 |
| `_with_whipped_cream_and_berries}` | 0xdd |
| `_with_crushed_sugar_and_almonds}` | 0xc7 |

Joining the two fragments gives a coherent cake description:

```
flag{coffee_custard_cake_glazed_with_clotted_cream_and_berries}
```

Nice detail: `CRC8("552") = 0x07` and `CRC8("555") = 0x12`, i.e. the two
checksums are also the CRC-8 of the two "featured" page numbers, in reverse
order. Either way you read note `#2`, it points at the same two pages
(552 → 7E1 holds the head, 555 → 3C9 … and 4F0 holds the tail).

---

## 8. Step 6 — sanity checks

* `7E1/35` is transmitted at `21:04:55`, i.e. right after RED was pressed at
  19 s — the subpage Grandpa was actually looking at.
* `flag{` + `_with_...}` join without a gap, and the sentence
  "coffee custard cake glazed with clotted cream and berries" is grammatical.
* Both fragments decode from the same 5×7 font, and the whole 96-fragment set
  decodes with **zero** unknown glyphs — the font table is complete, so there is
  no OCR guesswork in the flag text itself.
* `555`'s "Lucky code" is a lone flag with no checksum and is explicitly labelled
  *lucky* (i.e. a guess) — the CEC checksums never point at it.

---

## 9. The flag — and the open question

The solve above is fully determined: the checksums select exactly one head and
one tail out of 96 fragments, and the result is

```
flag{coffee_custard_cake_glazed_with_clotted_cream_and_berries}
```

**However, this value was submitted to the platform and rejected.** So either

* the checker expects a different string (for example the answer-page flavour
  spelled differently, or the `555` "Lucky code" `flag{coffee_velvet_muffin}`,
  or one of the four plaintext gateaux on `7E1`), or
* the intended pairing is different from the CRC-8 one.

The most likely alternatives, in order of plausibility:

| Candidate | Why |
|-----------|-----|
| `flag{coffee_custard_cake_glazed_with_clotted_cream_and_berries}` | unique CRC-8 pair (0x12 / 0x07) |
| `shellmates{coffee_custard_cake_glazed_with_clotted_cream_and_berries}` | same, with the `shellmates{...}` prefix every other BSides Algiers challenge uses |
| `flag{coffee_velvet_muffin}` | concealed plaintext on page 555, the "other" page from note `#2` |
| `flag{coconut_marble_gateau}` / `flag{lemon_marble_gateau}` / `flag{ginger_cheese_gateau}` / `flag{toffee_fudge_pudding}` | concealed plaintext on page 7E1 |

Everything else in the stream (the other 94 fragments, the other gateaux, the
weather/sport/news filler) is decoy material.

> **Note for the repo table:** this challenge is marked *solved* but the flag
> value is **unverified** — the string above is the strongest candidate, not a
> confirmed submission.

---

## 10. Rebuilding it yourself

```bash
cd misc/challenges/couch-potato
python3 solution/ir_cec.py   files/living_room.sr      # RC-5 keys + CEC OSD
python3 solution/teletext.py files/teletext.t42        # pages + 96 fragments + CRC hits
python3 solution/teletext.py files/teletext.t42 --render   # PNGs in /tmp
```

Tools used: Python 3, `numpy`, `Pillow` (only for the optional PNG rendering),
and any text editor. No teletext library was needed — the `.t42` format is small
enough to parse by hand.
