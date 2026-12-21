#!/usr/bin/env python3
"""Solve SignalTa3Bladi (BSides Algiers 2k26, Reverse, id 108).

L'APK dz.wasla.messenger est une app React Native (Hermes bytecode).
Le code JS (bundle décompilé) montre :
  - la base SQLite wasla.db stocke, pour chaque message, un nonce et un body
    chiffrés avec ChaCha20-Poly1305 (AEAD) ;
  - la clé est dérivée par HKDF-SHA256 :
        ikm   = hex(vault_seed)                       (shared_prefs)
        salt  = "wasla::vault::v3::dz|" + LINK_CODE   (sans tirets, majuscules)
        info  = "wasla-local-message-key"
        len   = 32
  - le link code (12 hex) est visible sur la capture d'écran de la tâche
    récente Wasla (snapshots/11.jpg) : 2F46 DF90 5730
    -> LINK_CODE = "2F46DF905730"
  - AAD = conversation_id, puis le clair est décodé UTF-8.

Usage: python3 solve.py
"""
import base64
import hashlib
import re
import sqlite3
import tempfile
import zipfile
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parent
ZIP = BASE / "signalta3bladi-phone.zip"
LINK_CODE = "2F46DF905730"  # snapshot 11.jpg : "2F46 DF90 5730"


def main():
    work = Path(tempfile.mkdtemp(prefix="signalta3bladi_"))
    with zipfile.ZipFile(ZIP) as z:
        db_bytes = z.read("data/user/0/dz.wasla.messenger/databases/wasla.db")
        prefs_xml = z.read("data/user/0/dz.wasla.messenger/shared_prefs/wasla_identity.xml")
        snapshot = z.read("data/system_ce/0/snapshots/11.jpg")

    (work / "snap11.jpg").write_bytes(snapshot)
    db_path = work / "wasla.db"
    db_path.write_bytes(db_bytes)

    # --- Identité / seed ---------------------------------------------------
    root = ET.fromstring(prefs_xml)
    seed_hex = None
    handle = None
    for item in root.findall("string"):
        if item.attrib.get("name") == "vault_seed":
            seed_hex = item.text
        if item.attrib.get("name") == "handle":
            handle = item.text
    print(f"[+] handle={handle} vault_seed={seed_hex}")
    seed = bytes.fromhex(seed_hex)

    # --- Dérivation de clé (HKDF-SHA256) -----------------------------------
    salt = ("wasla::vault::v3::dz|" + LINK_CODE).encode()
    info = b"wasla-local-message-key"
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=salt, info=info).derive(seed)
    print(f"[+] link code={LINK_CODE}")
    print(f"[+] clé={key.hex()}")
    print(f"[+] fingerprint={hashlib.sha256(key).hexdigest()[:16]}")

    # --- Déchiffrement des messages ---------------------------------------
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT m._id, m.conversation_id, m.sender, m.sent_at, m.nonce, m.body "
        "FROM messages m ORDER BY m.sent_at"
    ).fetchall()
    aead = ChaCha20Poly1305(key)
    flag = None
    for r in rows:
        nonce, body = bytes(r["nonce"]), bytes(r["body"])
        aad = r["conversation_id"].encode()
        try:
            plain = aead.decrypt(nonce, body, aad).decode("utf-8")
        except Exception:
            continue
        print(f"  [{r['_id']:>2}] {r['conversation_id']} / {r['sender']}: {plain!r}")
        m = re.search(r"shellmates\{[^}]+\}", plain)
        if m:
            flag = m.group(0)

    if not flag:
        raise SystemExit("flag introuvable")
    print("\n[+] FLAG =", flag)


if __name__ == "__main__":
    main()
