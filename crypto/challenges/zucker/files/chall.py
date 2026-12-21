import os
from Crypto.Util.number import getPrime, bytes_to_long

FLAG = os.environ.get("FLAG", "shellmates{dummy_flag_dummy_flag_dummy_flag}").encode()
assert 44 <= len(FLAG) <= 46


def cup():
    while True:
        p, q = getPrime(512), getPrime(512)
        if (p - 1) % 3 and (q - 1) % 3:
            return p * q


m = bytes_to_long(FLAG)
for _ in range(2):
    n = cup()
    print(f"{n = }\nc = {pow((m << 64) | bytes_to_long(os.urandom(8)), 3, n)}")
