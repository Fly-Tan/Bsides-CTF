#!/usr/bin/env python3
"""Solveur Zippet2 : différence d'en-tête local/central ZIP + historique DEFLATE."""
import codecs
import struct
import zlib
from pathlib import Path

ZIP = Path(__file__).parent / "Zippet2.zip"
z = ZIP.read_bytes()

# En-tête local
sig, ver, flags, method, mt, md, crc, local_cs, uncomp_sz, fnlen, exlen = struct.unpack(
    "<IHHHHHIIIHH", z[:30]
)
assert sig == 0x04034B50
data_start = 30 + fnlen + exlen
print(f"local header: method={method} crc=0x{crc:08x} cs={local_cs} us={uncomp_sz} data_start={data_start}")

# Répertoire central (EOCD)
eocd = z.rfind(b"PK\x05\x06")
assert eocd >= 0
cd_size, cd_off = struct.unpack_from("<II", z, eocd + 12)
cd = z[cd_off:cd_off + cd_size]
assert cd[:4] == b"PK\x01\x02"
central_cs = struct.unpack_from("<I", cd, 20)[0]
central_us = struct.unpack_from("<I", cd, 24)[0]
print(f"central dir: cs={central_cs} us={central_us} cd_off={cd_off} (gap={cd_off - (data_start + local_cs)} octets)")

# Le flux deflate « officiel » (taille du répertoire central) se termine avant
# les 47 octets cachés.
dec = zlib.decompressobj(-15)
plain = dec.decompress(z[data_start:data_start + local_cs])
assert len(plain) == central_us == 16384
hidden = dec.unused_data
print(f"data.bin décompressé: {len(plain)} octets ; caché après le flux: {len(hidden)} octets")
print("hidden hex:", hidden.hex())

# Le flux caché est un second flux deflate brut qui référence l'historique
# LZ77 (fenêtre glissante) de data.bin comme dictionnaire prédéfini.
for zdict in (plain[-32768:], plain):
    try:
        d2 = zlib.decompressobj(-15, zdict=zdict)
        msg = d2.decompress(hidden)
        if d2.eof:
            print("décompressé avec dictionnaire:", msg.decode())
            break
    except zlib.error as exc:
        print("échec dictionnaire:", exc)
        raise

flag = codecs.decode(msg.decode(), "rot_13")
print("FLAG:", flag)
