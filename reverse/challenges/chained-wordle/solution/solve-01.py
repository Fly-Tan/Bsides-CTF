#!/usr/bin/env python3
"""Solve Chained Wordle (BSides Algiers 2k26, Reverse, id 62).

Le binaire est un ELF strippé contenant quatre sections chiffrées :
  .chk1 (partie 1), .chk2 (partie 2), .chk3 (partie 3) et .fin.
Chaque étage est déchiffré à la volée avec un xorshift32 dont la graine est
les 4 premiers octets du MD5 de la réponse précédente, puis exécuté.

La partie 1 utilise la graine fixe 0xb10c5eed (visible dans main à 0x401006).
On retrouve ensuite la chaîne MD5 -> graine suivante en lisant les structures
"CHNK" déchiffrées.

Usage: python3 solve.py
"""
import hashlib
import struct
from pathlib import Path

BASE = Path(__file__).resolve().parent
BINARY = BASE / "chained_wordle"
ALPHABET = b"abcdefghijklmnopqrstuvwxyz0123456789"


def decrypt_chunk(data: bytes, off: int, size: int, seed: int) -> bytes:
    """Reproduit 0x400cd0 : xorshift32 + ror(al,3) - i ^ k."""
    out = bytearray()
    for i in range(size):
        seed ^= (seed << 13) & 0xFFFFFFFF
        seed ^= seed >> 17
        seed ^= (seed << 5) & 0xFFFFFFFF
        seed &= 0xFFFFFFFF
        al = data[off + i]
        al = ((al >> 3) | (al << 5)) & 0xFF  # ror al, 3
        out.append((((al - i) & 0xFFFFFFFF) ^ seed) & 0xFF)
    return bytes(out)


def read_struct(buf: bytes, off: int):
    """Lit un 'CHNK' + longueur (1 octet) + MD5 cible (16 octets)."""
    assert buf[off:off + 4] == b"CHNK", buf[off:off + 4]
    ln = buf[off + 4]
    digest = buf[off + 5:off + 21]
    return ln, digest


def main():
    data = BINARY.read_bytes()

    # --- Étage 1 : .chk1 avec la graine fixe 0xb10c5eed -------------------
    chk1 = decrypt_chunk(data, 0x3000, 0x2CF, 0xB10C5EED)
    assert chk1[:4] == b"\xf3\x0f\x1e\xfa"  # endbr64

    len1, digest1 = read_struct(chk1, 0x220)     # 0x403220
    seed2 = struct.unpack("<I", digest1[:4])[0]
    print(f"[1] longueur={len1}  md5={digest1.hex()}  seed2={seed2:#x}")

    # --- Étage 2 : .chk2, graine = premiers 4 octets de digest1 -----------
    chk2 = decrypt_chunk(data, 0x4000, 0xD5, seed2)
    assert chk2[:4] == b"\xf3\x0f\x1e\xfa"
    len2, digest2 = read_struct(chk2, 0xC0)      # 0x4040c0
    seed3 = struct.unpack("<I", digest2[:4])[0]
    print(f"[2] longueur={len2}  md5={digest2.hex()}  seed3={seed3:#x}")

    # --- Étage 3 : .chk3 ---------------------------------------------------
    chk3 = decrypt_chunk(data, 0x5000, 0xD5, seed3)
    assert chk3[:4] == b"\xf3\x0f\x1e\xfa"
    len3, digest3 = read_struct(chk3, 0xC0)      # 0x4050c0
    seed4 = struct.unpack("<I", digest3[:4])[0]
    print(f"[3] longueur={len3}  md5={digest3.hex()}  seed4={seed4:#x}")

    # --- Étage final : .fin, vérifie le MD5 de shellmates{p1_p2_p3} --------
    fin = decrypt_chunk(data, 0x6000, 0xD5, seed4)
    assert fin[:4] == b"\xf3\x0f\x1e\xfa"
    final_digest = fin[0xC5:0xD5]                # 0x4060c5
    print(f"[4] md5 final={final_digest.hex()}")

    # --- Réponses trouvées par cassage MD5 --------------------------------
    # p2 : brute-force complet de l'alphabet (36^4 ~ 1.7M) en ~1 seconde.
    # p1/p3 : mots anglais + substitutions leet (a->4,e->3,i->1,o->0,...),
    #          sur les wordlists (rockyou, /usr/share/dict).
    parts = ["3x3cut3", "th3n", "d3crypt"]
    print("[*] réponses :", parts)

    # Vérifications par recoupement avec les hashs du binaire
    for p, target, ln in zip(parts, (digest1, digest2, digest3), (len1, len2, len3)):
        h = hashlib.md5(p.encode()).digest()
        assert len(p) == ln, (p, len(p), ln)
        assert h == target, (p, h.hex(), target.hex())
        assert all(c in ALPHABET for c in p.encode())

    flag = "shellmates{%s}" % "_".join(parts)
    assert hashlib.md5(flag.encode()).digest() == final_digest

    # Vérification finale en exécutant le vrai binaire en mode non-tty
    # (copie temporaire car le fichier fourni n'a pas le bit +x)
    import os
    import shutil
    import subprocess
    import tempfile
    tmpdir = tempfile.mkdtemp(prefix="wordle_")
    exe = os.path.join(tmpdir, "chained_wordle")
    shutil.copyfile(BINARY, exe)
    os.chmod(exe, 0o755)
    res = subprocess.run(
        [exe], input=("\n".join(parts) + "\n").encode(),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10,
    )
    out = res.stdout.decode(errors="replace")
    assert flag in out, out
    print("[+] sortie du binaire :")
    print(out)
    print("[+] FLAG =", flag)


if __name__ == "__main__":
    main()
