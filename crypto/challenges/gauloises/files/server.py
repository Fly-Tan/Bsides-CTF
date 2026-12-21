import time
from Crypto.Util.number import getPrime

with open("flag.txt", "rb") as f:
    flag = f.read().strip().decode()

e = 17
while True:
    p, q = getPrime(512), getPrime(512)
    if (p - 1) % e and (q - 1) % e:
        break

n = p * q
dp, dq = pow(e, -1, p - 1), pow(e, -1, q - 1)

M = (1 << 32) - 1
P = [(p >> (32 * i)) & M for i in range(16)]
Q = [(q >> (32 * i)) & M for i in range(16)]
DP = [(dp >> (32 * i)) & M for i in range(16)]
DQ = [(dq >> (32 * i)) & M for i in range(16)]

w = [
    (P[i] ^ (DP[i] >> 3)) + ((Q[i] ^ DQ[i]) << 8) + (P[i] & Q[i])
    for i in range(16)
]

print(f"n = {n}")
print(f"e = {e}")
print(f"w = {w}", flush=True)

start = time.time()

try:
    ans_p = int(input("p = ").strip())
    ans_q = int(input("q = ").strip())
except (ValueError, EOFError):
    exit()

if time.time() - start > 5:
    print("Too slow")
elif {ans_p, ans_q} == {p, q}:
    print(f"Well done here is your flag: {flag}")
else:
    print("Wrong")
