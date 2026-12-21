#!/usr/bin/env python3
"""
The BSides Secret (blockchain, id 88) — solveur automatique.

Déroulé :
  1. GET /challenge -> challenge PoW pwn.red, on le résout (10 000 itérations
     de x = 1 ^ pow(x, 2^1277, 2^1279-1)).
  2. POST /solution -> débloque le lancement.
  3. POST /launch -> récupère RPC_URL, PRIVKEY, SETUP_CONTRACT_ADDR, WALLET_ADDR.
  4. On lit TARGET() sur Setup, puis encryptedFlag (slot 0) et hashedFlag (slot 1)
     dans le contrat cible.
  5. La clé a seulement 16 bits d'entropie : on brute-force k de 0 à 65535 et on
     garde celui pour lequel keccak256((encryptedFlag ^ k).to_bytes(32,'big'))
     == hashedFlag. (Sur la chaîne, une tx historique appelait déjà talk(0xd798),
     ce qui donne aussi la clé directement.)
  6. On envoie talk(bytes32 key) depuis WALLET_ADDR avec PRIVKEY : le contrat
     passe solver = msg.sender, donc Setup.isSolved() devient true.
  7. GET /flag avec le cookie de session -> flag CTFd.

Prérequis : python3, requests, pycryptodome, gmpy2 (optionnel mais accélère
beaucoup), cast (Foundry) dans le PATH.
"""
import base64
import json
import os
import re
import subprocess
import sys
import time

import requests
from Crypto.Hash import keccak

try:
    import gmpy2
except ImportError:
    gmpy2 = None

BASE = "https://blockchain-bsides-secret.challenges.bsides.shellmates.club"
E_S = (1 << 1279) - 1
E_E = 1 << 1277
VOICE_TOPIC = "0x8be9391af7bcf072cee3c17fdbdfa444b42ad0d498941bcd0eb684da1ebe0d62"


def rpc_call(session, url, method, params):
    r = session.post(url, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(f"RPC {method}: {data['error']}")
    return data["result"]


def solve_pow(challenge: str) -> str:
    ver, d_b64, x_b64 = challenge.split(".")
    assert ver == "s"
    d = int.from_bytes(base64.b64decode(d_b64), "big")
    x = int.from_bytes(base64.b64decode(x_b64), "big")
    if gmpy2 is not None:
        x = gmpy2.mpz(x)
        e = gmpy2.mpz(E_E)
        mod = gmpy2.mpz(E_S)
        for _ in range(d):
            x = gmpy2.mpz(1) ^ gmpy2.powmod(x, e, mod)
        x = int(x)
    else:
        for _ in range(d):
            x = 1 ^ pow(x, E_E, E_S)
    out = x.to_bytes((1279 + 7) // 8, "big")
    return "s." + base64.b64encode(out).decode()


def cast(*args):
    res = subprocess.run(["cast", *args], capture_output=True, text=True, timeout=60)
    if res.returncode != 0:
        raise RuntimeError(f"cast {' '.join(args[:3])} a échoué : {res.stderr.strip()}")
    return res.stdout.strip()


def main():
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0"

    print("[1] Récupération du challenge PoW")
    chal = session.get(BASE + "/challenge", timeout=20).json()["challenge"]
    print("    challenge :", chal)
    t0 = time.time()
    sol = solve_pow(chal)
    print(f"    PoW résolu en {time.time() - t0:.1f}s")

    r = session.post(BASE + "/solution", json={"solution": sol}, timeout=30)
    print("[2] /solution :", r.status_code, r.text)
    r.raise_for_status()

    r = session.post(BASE + "/launch", timeout=60)
    print("[3] /launch :", r.status_code)
    r.raise_for_status()
    data = r.json()
    creds = {}
    for k, v in data.items():
        if isinstance(v, dict):
            creds.update(v)
    rpc_url = creds["RPC_URL"].replace("{ORIGIN}", BASE)
    privkey = creds["PRIVKEY"]
    setup = creds["SETUP_CONTRACT_ADDR"]
    wallet = creds["WALLET_ADDR"]
    print("    RPC    :", rpc_url)
    print("    SETUP  :", setup)
    print("    WALLET :", wallet)

    # TARGET() sur Setup
    target = cast("call", "--rpc-url", rpc_url, setup, "TARGET()(address)")
    player = cast("call", "--rpc-url", rpc_url, setup, "PLAYER()(address)")
    print("[4] TARGET =", target, " PLAYER =", player)

    enc = int(cast("storage", "--rpc-url", rpc_url, target, "0"), 16)
    hashed = bytes.fromhex(cast("storage", "--rpc-url", rpc_url, target, "1")[2:])
    print("    encryptedFlag =", enc.to_bytes(32, "big").hex())
    print("    hashedFlag    =", hashed.hex())

    # Recherche de la clé 16 bits : keccak256(flag) == hashedFlag
    print("[5] Brute-force de la clé (65536 candidats)...")
    key = None
    enc_bytes = enc.to_bytes(32, "big")
    for k in range(1 << 16):
        flag = (enc ^ k).to_bytes(32, "big")
        h = keccak.new(digest_bits=256)
        h.update(flag)
        if h.digest() == hashed:
            key = k
            flag_found = flag
            break
    if key is None:
        raise SystemExit("Aucune clé sur 16 bits trouvée : la clé est peut-être plus grande.")

    # Vérification par recoupement avec l'historique on-chain : tx(s) contenant Voice(5)
    logs = rpc_call(session, rpc_url, "eth_getLogs", [{
        "address": target.lower(),
        "fromBlock": "0x0",
        "toBlock": "latest",
        "topics": [VOICE_TOPIC, "0x" + (5).to_bytes(32, "big").hex()],
    }])
    print(f"    clé trouvée = {key} (0x{key:x}) ; logs Voice(5) = {len(logs)}")
    if logs:
        tx = rpc_call(session, rpc_url, "eth_getTransactionByHash", [logs[-1]["transactionHash"]])
        print("    tx historique avec Voice(5) :", logs[-1]["transactionHash"])
        print("    calldata de cette tx        :", tx["input"])
        if tx["input"].endswith(f"{key:064x}"):
            print("    (la calldata de la tx historique confirme la clé)")

    print("    flag secret (bytes32) =", "0x" + flag_found.hex())
    print("    ascii                 =", flag_found.rstrip(b"\x00").decode("latin1", errors="replace"))

    solved = cast("call", "--rpc-url", rpc_url, setup, "isSolved()(bool)")
    if solved != "true":
        print("[6] Appel de talk(key) depuis WALLET pour devenir solver...")
        out = cast("send", "--rpc-url", rpc_url, "--private-key", privkey,
                   target, "talk(bytes32)", "0x" + f"{key:064x}")
        print("    tx talk envoyée :", out.splitlines()[0] if out else "ok")
        solved = cast("call", "--rpc-url", rpc_url, setup, "isSolved()(bool)")
    print("    isSolved =", solved)
    if solved != "true":
        raise SystemExit("Le contrat n'est pas marqué résolu.")

    r = session.get(BASE + "/flag", timeout=30)
    print("[7] /flag :", r.status_code, r.text)
    m = re.search(r"shellmates\{[^}]+\}", r.text)
    if m:
        print("\nFLAG:", m.group(0))
    else:
        print("Pas de flag dans la réponse /flag")


if __name__ == "__main__":
    main()
