from Crypto.Util.number import long_to_bytes

p = ...
x_n = ...
y_n = ...

num = 3 * (2 * x_n - y_n)
den = -2 * x_n + 2 * y_n + 1
n = num * pow(den % p, -1, p) % p

print(long_to_bytes(n))
