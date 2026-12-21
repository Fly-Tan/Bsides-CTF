from Crypto.Util.number import getPrime, GCD, isPrime, bytes_to_long
from secrets import randbelow

flag = open("flag.txt", "rb").read().strip()
m = bytes_to_long(flag)
e = 65537

while True:
    p = getPrime(512)
    q = p + 2 * randbelow(2**20)
    while not isPrime(q):
        q += 2

    n = p * q
    phi = (p - 1) * (q - 1)
    if p != q and GCD(e, phi) == 1:
        break

c = pow(m, e, n)
