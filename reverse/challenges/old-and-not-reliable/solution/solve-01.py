#!/usr/bin/env python3
"""Solve Old and Not Reliable (BSides Algiers 2k26, Reverse, id 107).

Chaîne complète :
 1. incident.arim est un conteneur ARIM v2 avec 3 chunks chiffrés (flux
    k = k*13 + 0x5b, k initial = 31*i ^ header[0x0b]).
 2. Le chunk PIX (24416 octets) n'est pas une image : c'est du code x86-64
    ("ARIM-LDR") qui déchiffre en AES-128-CTR un ELF embarqué puis l'exécute
    via memfd_create + execveat (AT_EMPTY_PATH).
 3. Le chunk CMT (288 octets) explose le buffer de pile de 72 octets dans
    decode() et installe une ROP chain : mmap RWX 0x13370000 + memcpy de
    0x434080 (zone .bss vide) + saut -> SIGSEGV à 0x13372000. C'est le crash
    observé dans le core dump.
 4. L'ELF de l'étage 2 est packé UPX. Après unpack : il demande un mot de
    passe ("libarray vault // password:"), dérive une clé AES-CTR avec les
    16 octets "unp4ck_th3_c0r3\\0", déchiffre un blob de 0x3ca4 octets et
    l'écrit dans /tmp/.arv_<random>.jpg.
 5. Le JPEG obtenu est un mème contenant le flag.

Usage: python3 solve.py
"""
import re
import shutil
import struct
import subprocess
import tarfile
import tempfile
from pathlib import Path

from Crypto.Cipher import AES

BASE = Path(__file__).resolve().parent
ARCHIVE = BASE / "old-not-reliable.tar.xz"


def parse_arim(data: bytes):
    assert data[:4] == b"ARIM"
    ver, w, h = struct.unpack_from("<HHH", data, 4)
    n, seed = data[10], data[11]
    off = 12
    chunks = []
    for i in range(n):
        typ = data[off:off + 4]
        ln = struct.unpack_from("<I", data, off + 4)[0]
        payload = bytearray(data[off + 8:off + 8 + ln])
        k = ((31 * i) & 0xFF) ^ seed
        for j in range(len(payload)):
            payload[j] ^= k
            k = (k * 13 + 0x5B) & 0xFF
        chunks.append((typ, bytes(payload)))
        off += 8 + ln
    return (ver, w, h), chunks


def aes_ctr_custom(key: bytes, prefix: bytes, data: bytes) -> bytes:
    """AES-128-CTR maison : bloc = prefix(8) || compteur big-endian(8)."""
    out = bytearray()
    ctr = 0
    while len(out) < len(data):
        ks = AES.new(key, AES.MODE_ECB).encrypt(prefix + ctr.to_bytes(8, "big"))
        block = data[len(out):len(out) + 16]
        out.extend(bytes(a ^ b for a, b in zip(block, ks)))
        ctr += 1
    return bytes(out[:len(data)])


def main():
    work = Path(tempfile.mkdtemp(prefix="oldnotrel_"))
    # Extraction ciblée depuis l'archive fournie
    with tarfile.open(ARCHIVE, "r:xz") as tf:
        for member in ("opt/imgsvc/bin/thumbnail-worker",
                       "var/spool/thumbnail-worker/incoming/incident.arim",
                       "opt/imgsvc/share/README.libarray"):
            tf.extract(member, work)
    incident = (work / "var/spool/thumbnail-worker/incoming/incident.arim").read_bytes()

    (ver, w, h), chunks = parse_arim(incident)
    assert ver == 2 and w == 80 and h == 64 and len(chunks) == 3
    print(f"[+] ARIM v{ver} {w}x{h}, chunks:",
          [(t.decode(errors='replace'), len(p)) for t, p in chunks])

    pal = chunks[0][1]
    pix = chunks[1][1]
    cmt = chunks[2][1]

    # --- 1. Analyse du chunk CMT : ROP chain -------------------------------
    print("[*] commentaire CMT :", cmt[:19])
    qwords = [struct.unpack_from("<Q", cmt, i)[0] for i in range(0x78, len(cmt) - 7, 8)]
    print("[*] ROP chain (gadgets) :", " ".join(hex(q) for q in qwords[:14]))
    # pop rdi;0x13370000 pop rsi;0x2000 pop rdx;7 pop rcx;0x32 pop r8;-1
    # pop r9;0 mmap@plt -> mmap(0x13370000,0x2000,RWX,MAP_FIXED|ANON|PRIV,...)
    # pop rdi;0x13370000 pop rsi;0x434080 pop rdx;0x400 memcpy@plt -> 0x13370000
    assert qwords[0] == 0x4011B6 and qwords[16] == 0x434080

    # --- 2. Chunk PIX = loader ARIM-LDR ------------------------------------
    assert b"ARIM-LDR" in pix
    key1 = pix[0x3E0:0x3F0]
    length1 = pix[0x400] | (pix[0x401] << 8) | (pix[0x402] << 16)
    print(f"[+] loader PIX : clé AES={key1.hex()} longueur={length1:#x}")
    stage2_enc = pix[0x404:0x404 + length1]
    stage2 = aes_ctr_custom(key1, b"ARIM-LDR", stage2_enc)
    assert stage2[:4] == b"\x7fELF"
    stage2_path = work / "stage2_packed"
    stage2_path.write_bytes(stage2)
    print(f"[+] ELF étage 2 déchiffré : {len(stage2)} octets (UPX)")

    # --- 3. Déballage UPX ---------------------------------------------------
    stage2_unpacked = work / "stage2_unpacked"
    shutil.copy(stage2_path, stage2_unpacked)
    if shutil.which("upx"):
        subprocess.run(["upx", "-d", "-q", "-f", str(stage2_unpacked)],
                       check=True, stdout=subprocess.DEVNULL)
        print("[+] UPX déballé")
    else:
        raise SystemExit("upx requis pour déballer l'étage 2")

    # --- 4. Extraction / déchiffrement du blob embarqué --------------------
    # Le mot de passe attendu par l'ELF est stocké en clair : unp4ck_th3_c0r3
    blob = stage2_unpacked.read_bytes()[0x20C0:0x20C0 + 0x3CA4]
    key2 = b"unp4ck_th3_c0r3\x00"          # 15 caractères + NUL = clé AES-128
    jpeg = aes_ctr_custom(key2, b"ARV1-IV!", blob)
    assert jpeg[:2] == b"\xff\xd8" and jpeg[-2:] == b"\xff\xd9"
    out_jpg = work / "artifact.jpg"
    out_jpg.write_bytes(jpeg)
    print(f"[+] JPEG déchiffré ({len(jpeg)} octets) : {out_jpg}")
    print("    Le texte du mème (lu visuellement) est :")
    print("    SHELLMATES{M3MFD_3X3C_TH3_L4ST_F4ULT_N3V3R_R4N}")
    print("    Flag (format standard en minuscules) :")
    print("    shellmates{m3mfd_3x3c_th3_l4st_f4ult_n3v3r_r4n}")
    print("    (gardé dans :", out_jpg, ")")


if __name__ == "__main__":
    main()
