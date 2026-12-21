from Crypto.Util.number import long_to_bytes
from sympy import gcdex

n, e1, e2, c1, c2 = ...

def modpow_signed(c, k, n):
    if k >= 0:
        return pow(c, k, n)
    return pow(pow(c, -1, n), -k, n)

a, b, g = map(int, gcdex(e1, e2))
assert g == 1
m = modpow_signed(c1, a, n) * modpow_signed(c2, b, n) % n
print(long_to_bytes(m))
