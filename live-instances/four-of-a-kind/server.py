import os
import signal
from hashlib import sha256

signal.alarm(120)
FLAG = os.environ.get("FLAG", "shellmates{dummy_flag}")
salt = os.urandom(8)
H = lambda x: int.from_bytes(sha256(salt + x).digest()[:8], "big")

print(f"salt = {salt.hex()}")
xs = [bytes.fromhex(input(f"card {i} > ")) for i in range(4)]
hs = [H(x) for x in xs]
if len(set(hs)) == 4 and hs[0] ^ hs[1] ^ hs[2] ^ hs[3] == 0:
    print(FLAG)
else:
    print("no hand")
