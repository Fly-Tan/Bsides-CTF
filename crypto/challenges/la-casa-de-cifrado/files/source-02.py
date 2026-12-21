from gmpy2 import iroot
from Crypto.Util.number import long_to_bytes

m, exact = iroot(c, 3)
if exact:
    print(long_to_bytes(int(m)))
