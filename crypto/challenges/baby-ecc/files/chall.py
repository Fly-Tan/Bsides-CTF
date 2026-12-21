from hashlib import sha256
from secrets import randbelow

from Crypto.Util.number import bytes_to_long

from helper import G, mul, n


def sign(msg, d, k):
    z = bytes_to_long(sha256(msg).digest())
    R = mul(k, G)
    r = R[0] % n
    s = (pow(k, -1, n) * (z + r * d)) % n
    return r, s, z


with open("flag.txt", "rb") as f:
    flag = f.read().strip()

d = bytes_to_long(flag)
k = randbelow(n - 1) + 1 # My nonce

msg1 = b"Welcome to Bsides Algiers 2026"
msg2 = b"really hoping you will enjoy it"

r1, s1, z1 = sign(msg1, d, k)
r2, s2, z2 = sign(msg2, d, k) # Ops!

assert s1 != s2

with open("output.txt", "w") as f:
    f.write(f"r = {r1}\n")
    f.write(f"s1 = {s1}\n")
    f.write(f"s2 = {s2}\n")
    f.write(f"z1 = {z1}\n")
    f.write(f"z2 = {z2}\n")
    f.write(f"n = {n}\n")
