#!/usr/bin/env python3
"""
anonymous launch — carve the purged TLS key log out of the worker disk image.

Usage:
    python3 recover.py <path-to-cadence-worker-state.img> <output-keylog.txt>

The live tls/keylog.txt was deleted when the worker was recycled. Deleted ext4
blocks are usually still on disk: this script scans the raw image for the
CLIENT_TRAFFIC_SECRET lines and writes the contiguous run back to a file that
tshark can use with -o tls.keylog_file=<file>.
"""
import re
import sys
from pathlib import Path

PATTERNS = (
    b"CLIENT_TRAFFIC_SECRET_0",
    b"SERVER_TRAFFIC_SECRET_0",
    b"SERVER_HANDSHAKE_TRAFFIC_SECRET",
    b"CLIENTS_HANDSHAKE_TRAFFIC_SECRET",
)


def main(image: str, out: str) -> None:
    data = Path(image).read_bytes()
    hits = []
    for pat in PATTERNS:
        for m in re.finditer(re.escape(pat), data):
            hits.append(m.start())
    if not hits:
        sys.exit("no TLS key-log lines found in image")
    start = min(hits)
    # The log ends where the unallocated blocks are zeroed. We accept a small
    # run of non-newline bytes as the tail of the last line, then stop.
    end = data.find(b"\x00\x00\x00\x00", start)
    if end == -1:
        end = len(data)
    # Trim back to the end of the last complete newline.
    last_nl = data.rfind(b"\n", start, end)
    keylog = data[start:last_nl + 1]
    Path(out).write_bytes(keylog)
    print(f"recovered {len(keylog)} bytes, {keylog.count(bytes([10]))} lines -> {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
