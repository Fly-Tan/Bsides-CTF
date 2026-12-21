import secrets
from Crypto.Util.number import getPrime, bytes_to_long

p = getPrime(512)
q = getPrime(512)
n = p * q

m = open("flag.txt", "rb").read()
e = 65537
ct = pow(bytes_to_long(m), e, n)

with open("output.txt", "w") as f:
    f.write(f"n = {n}\n")
    f.write(f"e = {e}\n")
    f.write(f"ct = {ct}\n")

M = (1 << 32) - 1
A = [(p >> (32 * i)) & M for i in range(16)]
B = [(q >> (32 * i)) & M for i in range(16)]

a = [(A[i] * B[i]) & M for i in range(16)]
b = [(A[i] + B[(i + 3) % 16]) & M for i in range(16)]
c = [A[(i + 5) % 16] ^ B[i] for i in range(16)]

with open("output.txt", "a") as f:
    f.write(f"a = {a}\n")
    f.write(f"b = {b}\n")
    f.write(f"c = {c}\n")
