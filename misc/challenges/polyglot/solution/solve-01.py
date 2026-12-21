#!/usr/bin/env python3
"""
Polyglot (misc, id 99) — solveur automatique.

Le service exécute le MÊME fichier avec python3, node, ruby et bash, en lui
passant sur stdin un token de 16 caractères ; chaque interpréteur doit produire
une transformation différente :
  python3 -> token inversé
  node    -> token en MAJUSCULES
  ruby    -> token deux fois
  bash    -> longueur du token (toujours 16)

Le fichier `polyglot_payload.txt` (à côté de ce script) est un polyglotte
4 langages construit avec des délimiteurs de chaînes/commentaires propres à
chaque langage. On le lit, on l'envoie en base64 au service TLS et on récupère
le flag.

Usage : python3 solve.py <host>   (host donné par docker_status, port 443 TLS)
"""
import base64
import os
import re
import socket
import ssl
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("HOST", "")
if not HOST:
    raise SystemExit("Usage: solve.py <host>")
PORT = 443

PAYLOAD_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "polyglot_payload.txt")


def main():
    payload = open(PAYLOAD_PATH, "rb").read()
    assert len(payload) < 4096
    ctx = ssl.create_default_context()
    s = ctx.wrap_socket(socket.create_connection((HOST, PORT), timeout=15), server_hostname=HOST)
    s.settimeout(2)

    banner = b""
    while b"file (base64):" not in banner:
        chunk = s.recv(4096)
        if not chunk:
            break
        banner += chunk
    print(banner.decode(errors="replace"))

    s.sendall(base64.b64encode(payload) + b"\n")
    out = b""
    while True:
        try:
            chunk = s.recv(4096)
            if not chunk:
                break
            out += chunk
        except socket.timeout:
            break
    text = out.decode(errors="replace")
    print(text)
    m = re.search(r"shellmates\{[^}]+\}", text)
    if m:
        print("FLAG:", m.group(0))
    else:
        raise SystemExit("Flag introuvable dans la réponse")


if __name__ == "__main__":
    main()
