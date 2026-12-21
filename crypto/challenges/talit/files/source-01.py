from itertools import product
from Crypto.Util.number import long_to_bytes
from sympy.ntheory.modular import crt

p = ...
q = ...
c = ...

rp = int(GF(p)(c).sqrt())
rq = int(GF(q)(c).sqrt())
n = p * q

for a, b in product((rp, (-rp) % p), (rq, (-rq) % q)):
    m = int(crt([p, q], [a, b])[0])
    assert pow(m, 2, n) == c % n
    out = long_to_bytes(m)
    if b"Alphactf{" in out:
        print(out)
