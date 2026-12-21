#!/usr/bin/env python3
"""Baby RSA (id 66) — factorisation de Fermat car p et q sont tres proches."""
import math
import re
import zipfile
from pathlib import Path

from Crypto.Util.number import long_to_bytes


def load_output(base: Path) -> str:
    txt = base / "output.txt"
    if txt.exists():
        return txt.read_text()
    with zipfile.ZipFile(base / "dist.zip") as zf:
        return zf.read("output.txt").decode()


def main() -> None:
    base = Path(__file__).resolve().parent
    text = load_output(base)
    n = int(re.search(r"n = (\d+)", text).group(1))
    e = int(re.search(r"e = (\d+)", text).group(1))
    c = int(re.search(r"c = (\d+)", text).group(1))

    if math.isqrt(n) ** 2 == n:
        raise SystemExit("n est un carre parfait, cas inattendu")

    a = math.isqrt(n) + 1
    for step in range(1_000_000):
        b2 = a * a - n
        b = math.isqrt(b2)
        if b * b == b2:
            p, q = a - b, a + b
            if p * q == n:
                break
        a += 1
    else:
        raise SystemExit("Fermat n'a rien trouve")

    print(f"[+] Fermat : trouve en {step} iteration(s)")
    print(f"[+] p = {p}")
    print(f"[+] q = {q}")
    print(f"[+] q - p = {q - p} (environ {abs(q - p).bit_length()} bits)")

    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    m = pow(c, d, n)
    flag = long_to_bytes(m).decode()
    print(f"[+] FLAG = {flag}")


if __name__ == "__main__":
    main()
