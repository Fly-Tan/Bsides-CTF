from math import gcd

p = gcd(n1, n2)
assert 1 < p < n1
q = n1 // p
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, n1)
