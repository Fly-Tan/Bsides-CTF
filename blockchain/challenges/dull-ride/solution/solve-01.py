#!/usr/bin/env python3
"""
Dull Ride (blockchain, id 124) — solveur automatique.

Énigme du contrat Guess :
  « I am the smallest number that can be written as the sum of two positive
    cubes in two different ways. »
C'est le nombre taxicab(2) de Hardy-Ramanujan : 1729
  = 1^3 + 12^3 = 9^3 + 10^3.
Le contrat vérifie keccak256(abi.encode(1729)) == ANSWER, ce qui correspond
bien au hash stocké (0x76771c...a210). Il suffit d'appeler guess(1729).

Déroulé :
  1. GET /challenge -> PoW pwn.red (d itérations de x = 1 ^ pow(x,2^1277,2^1279-1)).
  2. POST /solution.
  3. POST /launch -> RPC_URL, PRIVKEY, SETUP_CONTRACT_ADDR, WALLET_ADDR.
  4. On lit guessContract() sur Setup.
  5. cast send guess(1729) depuis le wallet joueur.
  6. Vérifie isSolved() == true puis GET /flag.

Prérequis : python3, requests, gmpy2 (optionnel), cast (Foundry).
"""
import base64
import json
import os
import re
import subprocess
import time

import requests

try:
    import gmpy2
except ImportError:
    gmpy2 = None

BASE = "https://blockchain-dull-ride.challenges.bsides.shellmates.club"
E_S = (1 << 1279) - 1
E_E = 1 << 1277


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


def cast(*args, timeout=120):
    res = subprocess.run(["cast", *args], capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"cast {' '.join(args[:4])} a échoué :\n{res.stderr}")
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

    r = session.post(BASE + "/launch", timeout=120)
    print("[3] /launch :", r.status_code)
    r.raise_for_status()
    data = r.json()
    print("    réponse launch :", json.dumps(data)[:500])

    creds = {}
    for v in data.values():
        if isinstance(v, dict):
            creds.update(v)
    rpc_url = creds["RPC_URL"].replace("{ORIGIN}", BASE)
    privkey = creds["PRIVKEY"]
    setup = creds["SETUP_CONTRACT_ADDR"]
    wallet = creds["WALLET_ADDR"]
    print("    RPC    :", rpc_url)
    print("    SETUP  :", setup)
    print("    WALLET :", wallet)

    guess_contract = cast("call", "--rpc-url", rpc_url, setup, "guessContract()(address)")
    print("[4] guessContract =", guess_contract)
    print("    solved avant =", cast("call", "--rpc-url", rpc_url, guess_contract, "solved()(bool)"))

    # Nombre taxicab(2) : plus petit entier somme de deux cubes positifs de
    # deux façons différentes.
    answer = 1729
    print(f"[5] Appel de guess({answer}) depuis le wallet joueur...")
    out = cast("send", "--rpc-url", rpc_url, "--private-key", privkey,
               guess_contract, "guess(uint256)", str(answer))
    print("    tx :", out.splitlines()[0] if out else "ok")

    solved = cast("call", "--rpc-url", rpc_url, setup, "isSolved()(bool)")
    print("    isSolved =", solved)
    if solved != "true":
        raise SystemExit("Le contrat n'est pas marqué résolu.")

    print("[6] GET /flag ...")
    r = session.get(BASE + "/flag", timeout=30)
    print("    /flag :", r.status_code, r.text)
    m = re.search(r"shellmates\{[^}]+\}", r.text)
    if m:
        print("\nFLAG:", m.group(0))
    else:
        print("Pas de flag dans la réponse /flag")


if __name__ == "__main__":
    main()
