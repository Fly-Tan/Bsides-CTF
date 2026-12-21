#!/usr/bin/env python3
"""Decode the two logic channels in living_room.sr.

probe 1 = IR receiver output (RC-5, 36 kHz carrier, active low)
probe 2 = HDMI-CEC (bit-banged, 3.6 ms per bit)

Usage:
    python3 ir_cec.py living_room.sr
"""
import io
import sys
import zipfile

import numpy as np

SAMPLERATE = 100_000  # Hz, from sr/metadata

# --------------------------------------------------------------------------
# remote_codes.txt: RC-5 system 0 = TV keys, system 2 = teletext keys
# --------------------------------------------------------------------------
KEYS_SYS0 = {
    0: "0", 1: "1", 2: "2", 3: "3", 4: "4",
    5: "5", 6: "6", 7: "7", 8: "8", 9: "9",
    16: "VOL+", 17: "VOL-", 32: "PROG+", 33: "PROG-",
    60: "TEXT", 55: "RED", 54: "GREEN", 50: "YELLOW", 52: "CYAN",
}
KEYS_SYS2 = {41: "HOLD", 43: "SIZE", 44: "REVEAL", 45: "MIX", 46: "CANCEL"}


def load_channels(path):
    """Return (ir, cec) as uint8 arrays of 0/1 samples."""
    with zipfile.ZipFile(path) as z:
        parts = sorted(n for n in z.namelist() if n.startswith("logic-1"))
        raw = b"".join(z.read(n) for n in parts)
    data = np.frombuffer(raw, dtype=np.uint8)
    return (data & 1), ((data >> 1) & 1)


# --------------------------------------------------------------------------
# RC-5
# --------------------------------------------------------------------------
def decode_rc5(ir):
    """Return a list of (time_seconds, system, command, toggle)."""
    low = np.flatnonzero(ir == 0)
    frames, start, prev = [], low[0], low[0]
    for i in low[1:]:
        if i - prev > 250:           # > 2.5 ms gap = new frame
            frames.append((start, prev + 1))
            start = i
        prev = i
    frames.append((start, prev + 1))

    out = []
    for s, e in frames:
        seg = ir[s:e]
        runs, p = [], 0
        for i in range(1, len(seg)):
            if seg[i] != seg[i - 1]:
                runs.append((int(seg[i - 1]), i - p))
                p = i
        runs.append((int(seg[-1]), len(seg) - p))

        # one bit = 889 us -> half bit = 444 us -> 44.4 samples;
        # this capture uses a 2x time base, so a half bit is ~88.5 samples.
        halves = []
        for level, dur in runs:
            halves += [level] * max(1, round(dur / 88.5))

        bits = None
        for lead in ([], [1]):
            for trail in ([], [1]):
                seq = lead + halves + trail
                if len(seq) != 28:
                    continue
                cand = []
                for k in range(14):
                    pair = (seq[2 * k], seq[2 * k + 1])
                    if pair == (1, 0):      # space then mark = logic 1
                        cand.append(1)
                    elif pair == (0, 1):    # mark then space = logic 0
                        cand.append(0)
                    else:
                        cand = None
                        break
                if cand:
                    bits = cand
                    break
            if bits:
                break
        if not bits:
            continue

        sys_addr = int("".join(map(str, bits[3:8])), 2)
        command = int("".join(map(str, bits[8:14])), 2)
        out.append((s / SAMPLERATE, sys_addr, command, bits[2]))
    return out


# --------------------------------------------------------------------------
# CEC
# --------------------------------------------------------------------------
def decode_cec(cec):
    """Return a list of (time_seconds, bytes) for every CEC frame."""
    low = np.flatnonzero(cec == 0)
    frames, start, prev = [], low[0], low[0]
    for i in low[1:]:
        if i - prev > 500:           # > 5 ms idle = new frame
            frames.append((start, prev + 1))
            start = i
        prev = i
    frames.append((start, prev + 1))

    out = []
    for s, e in frames:
        seg = cec[s:e]
        n = len(seg)
        i = 0
        while i < n and seg[i] == 0:      # start bit: 3.7 ms low
            i += 1
        if i < 250:
            continue
        while i < n and seg[i] == 1:      # short high after the start bit
            i += 1
        # data bit = 2.4 ms (240 samples).  A '0' is low for 1.5 ms, a '1' for
        # only 0.6 ms, so sampling 1 ms into the bit separates them.
        # Every byte in this capture occupies ten bit slots: the eight data
        # bits are followed by two padding bits.
        bits, pos = [], i
        while pos + 100 < n and len(bits) < 200:
            bits.append(0 if seg[pos + 100] == 0 else 1)
            pos += 240
        data = []
        for k in range(0, len(bits), 10):
            chunk = bits[k:k + 8]
            if len(chunk) == 8:
                data.append(int("".join(map(str, chunk)), 2))
        if data:
            out.append((s / SAMPLERATE, data))
    return out


def cec_text(payload):
    """Human readable part of a <Set OSD String> (opcode 0x64) frame."""
    if len(payload) > 3 and payload[1] == 0x64:
        return bytes(payload[3:]).decode("ascii", "replace")
    return ""


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "living_room.sr"
    ir, cec = load_channels(path)

    print("=== RC-5 key presses ===")
    last = None
    for t, sys_addr, cmd, toggle in decode_rc5(ir):
        table = KEYS_SYS0 if sys_addr == 0 else KEYS_SYS2
        key = table.get(cmd, "?")
        repeat = (sys_addr, cmd, toggle) == last
        last = (sys_addr, cmd, toggle)
        if not repeat:
            print("%8.3f s  system %d  cmd %2d  %-7s" % (t, sys_addr, cmd, key))

    print("\n=== CEC ===")
    for t, payload in decode_cec(cec):
        txt = cec_text(payload)
        if txt:
            print("%8.3f s  OSD %r" % (t, txt))


if __name__ == "__main__":
    main()
