from Crypto.Util.number import long_to_bytes

p = ...
n = ...          # recovered linearly from the coordinate ratios
print(long_to_bytes(n))
