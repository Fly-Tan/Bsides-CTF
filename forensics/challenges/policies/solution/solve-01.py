#!/usr/bin/env python3
"""Solveur Policies : déchiffrement d'un cpassword GPP puis archive ZIP AES."""
import base64
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

from Crypto.Cipher import AES

HERE = Path(__file__).parent
ZIP = HERE / "Policies.zip"

# Clé AES-256 publique utilisée par Microsoft pour chiffrer les cpassword GPP.
GPP_KEY = bytes.fromhex(
    "4e9906e8fcb66cc9faf49310620ffee8f496e806cc057990209b09a433b66c1b"
)


def decrypt_gpp(cpassword: str) -> str:
    data = base64.b64decode(cpassword + "=" * ((4 - len(cpassword) % 4) % 4))
    pt = AES.new(GPP_KEY, AES.MODE_CBC, b"\x00" * 16).decrypt(data)
    # PKCS#7
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        pt = pt[:-pad]
    return pt.decode("utf-16-le").rstrip("\x00")


with zipfile.ZipFile(ZIP) as zf:
    names = zf.namelist()
    groups_name = next(n for n in names if n.endswith("Groups.xml"))
    xml = zf.read(groups_name).decode()
    handover = zf.read("Policies/handover.zip")

m = re.search(r'cpassword="([^"]+)"', xml)
assert m, "cpassword introuvable"
cpassword = m.group(1)
print("Groups.xml:", groups_name)
print("cpassword:", cpassword)
password = decrypt_gpp(cpassword)
print("mot de passe GPP:", password)

with tempfile.TemporaryDirectory() as td:
    zp = Path(td) / "handover.zip"
    zp.write_bytes(handover)
    out = Path(td) / "out"
    subprocess.run(
        ["7z", "x", f"-p{password}", f"-o{out}", "-y", str(zp)],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    text = (out / "flag.txt").read_text()
    flag = next(line.strip() for line in text.splitlines() if "shellmates{" in line)
print("FLAG:", flag)
