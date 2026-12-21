#!/usr/bin/env python3
"""Decode teletext.t42, pull the concealed sixel text out of the answer pages
and check the CRC-8 clues.

Usage:
    python3 teletext.py teletext.t42            # list pages + fragments
    python3 teletext.py teletext.t42 --render   # also dump PNGs of the mosaics
"""
import re
import sys
from collections import Counter, defaultdict

HAMMING8 = [1,128,1,1,128,0,1,128,128,2,1,128,10,128,128,7,128,0,1,128,0,0,128,0,6,128,128,11,128,0,3,128,128,12,1,128,4,128,128,7,6,128,128,7,128,7,7,7,6,128,128,5,128,0,13,128,6,6,6,128,6,128,128,7,128,2,1,128,4,128,128,9,2,2,128,2,128,2,3,128,8,128,128,5,128,0,3,128,128,2,3,128,3,128,3,3,4,128,128,5,4,4,4,128,128,2,15,128,4,128,128,7,128,5,5,5,4,128,128,5,6,128,128,5,128,14,3,128,128,12,1,128,10,128,128,9,10,128,128,11,10,10,10,128,8,128,128,11,128,0,13,128,128,11,11,11,10,128,128,11,12,12,128,12,128,12,13,128,128,12,15,128,10,128,128,7,128,12,13,128,13,128,13,13,6,128,128,11,128,14,13,128,8,128,128,9,128,9,9,9,128,2,15,128,10,128,128,9,8,8,8,128,8,128,128,9,8,128,128,11,128,14,3,128,128,12,15,128,4,128,128,9,15,128,15,15,128,14,15,128,8,128,128,5,128,14,13,128,128,14,15,128,14,14,128,14]

# 5x7 pixel glyphs used by the hidden sixel text (6 pixels per teletext cell,
# 6 cells per character, 12 characters per text row).
FONT = {
    "...................................": " ",
    "..............................#####": "_",
    "...........###.....#.#####...#.####": "a",
    "...........###.#...#######.....###.": "e",
    "....#....#.##.##..###...##...#.####": "d",
    ".##....#....#....#....#....#...###.": "l",
    ".#....#...###...#....#....#..#..##.": "t",
    "..........#.##.##..##....#....#....": "r",
    "..........#.##.##..##...##...##...#": "n",
    "..#........##....#....#....#...###.": "i",
    "...........###.#.....###.....#####.": "s",
    "...........###.#...##...##...#.###.": "o",
    "..##..#..#.#...###...#....#....#...": "f",
    "...........###.#....#....#...#.###.": "c",
    "......#####...##...#.####....#.###.": "g",
    "#....#....#.##.##..##...##...##...#": "h",
    "..........#...##...##...##..##.##.#": "u",
    "..........#...##...##.#.##.#.#.#.#.": "w",
    "..........##.#.#.#.##.#.##...##...#": "m",
    "..........####.#...#####.#....#....": "p",
    ".#.....#....#.....#...#....#...#...": "}",
    "...#...#....#...#.....#....#.....#.": "{",
    "#....#....#.##.##..##...##...#####.": "b",
    "..........#...##...#.####....#.###.": "y",
    "..........#####...#...#...#...#####": "z",
    "#....#....#..#.#.#..##...#.#..#..#.": "k",
    "..........#...##...##...#.#.#...#..": "v",
}


# --------------------------------------------------------------------------
# .t42 parsing
# --------------------------------------------------------------------------
def load_pages(path):
    """Return a list of page transmissions, each with its decoded rows."""
    data = open(path, "rb").read()
    pages, current = [], {}
    for i in range(len(data) // 42):
        pkt = data[i * 42:(i + 1) * 42]
        a, b = HAMMING8[pkt[0]], HAMMING8[pkt[1]]
        if a == 0x80 or b == 0x80:
            continue
        mag = a & 7
        row = (b << 1) | (a >> 3)
        body = pkt[2:]
        if row == 0:
            page = ((HAMMING8[body[1]] & 0xF) << 4) | (HAMMING8[body[0]] & 0xF)
            s1, s2, s3, s4 = (HAMMING8[body[k]] for k in range(2, 6))
            sub = (s1 & 0xF) | ((s2 & 0x7) << 4) | ((s3 & 0xF) << 8) | ((s4 & 0x3) << 12)
            stamp = re.search(r"(\d\d:\d\d/\d\d)", "".join(
                chr(c & 0x7F) if 32 <= (c & 0x7F) < 127 else " " for c in body[8:]))
            rec = {"idx": i, "mag": mag, "page": page, "sub": sub,
                   "time": stamp.group(1) if stamp else "?", "rows": {0: body}}
            pages.append(rec)
            current[mag] = rec
        elif mag in current:
            current[mag]["rows"][row] = body
    return pages


def text_of(row):
    return "".join(chr(c & 0x7F) if 32 <= (c & 0x7F) < 127 else "{%02x}" % (c & 0x7F)
                   for c in row)


# --------------------------------------------------------------------------
# sixel ("mosaic") decoding
# --------------------------------------------------------------------------
def mosaic_mask(byte):
    """Teletext G0 block-mosaic character -> 2x3 pixel mask."""
    c = byte & 0x7F
    if c < 0x20:
        return 0
    return (c & 0x1F) | ((c & 0x40) >> 1)


def is_sixel_page(rows):
    d = rows.get(6, b"")
    return len(d) > 2 and (d[0] & 0x7F) == 0x17 and (d[1] & 0x7F) == 0x18


def bitmap(rows, first_row):
    """Render three teletext rows (9 scanlines, 80 pixels wide)."""
    grid = [[0] * 80 for _ in range(9)]
    for ri in range(3):
        d = rows.get(first_row + ri)
        if d is None:
            continue
        for ci, ch in enumerate(d):
            mask = mosaic_mask(ch)
            for bit in range(6):
                if mask >> bit & 1:
                    grid[ri * 3 + bit // 2][ci * 2 + bit % 2] = 1
    return grid


def decode_sixel(rows):
    out = []
    for first in (6, 9, 12):
        grid = bitmap(rows, first)
        for k in range(12):
            x0 = 4 + 6 * k
            key = "".join("".join("#" if grid[y][x0 + x] else "." for x in range(5))
                          for y in range(7))
            out.append(FONT.get(key, "?"))
    return "".join(out).rstrip()


# --------------------------------------------------------------------------
def crc8(s):
    c = 0
    for b in s.encode():
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "teletext.t42"
    pages = load_pages(path)

    first = {}
    for rec in pages:
        first.setdefault((rec["mag"], rec["page"], rec["sub"]), rec)

    print("=== pages in the stream ===")
    seen_pages = {}
    for rec in pages:
        seen_pages.setdefault((rec["mag"], rec["page"]), rec)
    for (mag, page), rec in sorted(seen_pages.items()):
        subs = sum(1 for k in first if k[:2] == (mag, page))
        print("%d%02X  %2d subpages  %s" % (mag, page, subs, text_of(rec["rows"][1])[:34].strip()))

    print("\n=== hidden sixel text per subpage ===")
    hits = []
    for key, rec in sorted(first.items()):
        if not is_sixel_page(rec["rows"]):
            continue
        frag = decode_sixel(rec["rows"])
        hits.append((key, frag))
        print("%d%02X/%2d  crc=%02x  %s" % (key[0], key[1], key[2], crc8(frag), frag))

    print("\n=== fragments matching the CEC checksums (0x12 / 0x07) ===")
    for key, frag in hits:
        if crc8(frag) in (0x12, 0x07):
            print("%d%02X/%2d  crc=%02x  %s" % (key[0], key[1], key[2], crc8(frag), frag))

    if "--render" in sys.argv:
        from PIL import Image
        for key, rec in sorted(first.items()):
            if not is_sixel_page(rec["rows"]):
                continue
            img = Image.new("L", (80, 27), 0)
            for first_row in (6, 9, 12):
                grid = bitmap(rec["rows"], first_row)
                for y in range(9):
                    for x in range(80):
                        if grid[y][x]:
                            img.putpixel((x, first_row // 3 * 9 - 18 + y), 255)
            img.resize((640, 216), Image.NEAREST).save(
                "/tmp/ttx_%d%02X_%02d.png" % key)


if __name__ == "__main__":
    main()
