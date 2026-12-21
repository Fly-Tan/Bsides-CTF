import math

a = math.isqrt(n) + 1
b2 = a*a - n
b = math.isqrt(b2)
print(b*b == b2)   # True
