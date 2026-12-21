import secrets
from hashlib import sha256
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Util.number import long_to_bytes

with open("flag.txt", "rb") as f:
    flag = f.read().strip()

mod = 2**127 - 1
D = [43, 52, 61, 70]
min = 31
max = 37
mask = (1 << (127 - min - max)) - 1
MAX_HINTS = 5

M = [
    [0] * i + [1] + [secrets.randbelow(6) + 1 for _ in range(3 - i)]
    for i in range(4)
]

W = [secrets.randbelow(2**d) for d in D]
T = [sum(M[i][j] * W[j] for j in range(4)) for i in range(4)]
b = secrets.randbelow(mod)
secret = sum(W[i] << sum(D[:i]) for i in range(4))

key = sha256(long_to_bytes(secret)).digest()
ciphertext = AES.new(key, AES.MODE_ECB).encrypt(pad(flag, 16))

hints_used = 0

while True:
    print("\n1. Get parameters")
    print("2. Get hint")
    print("3. Exit")
    try:
        choice = input("> ").strip()
    except EOFError:
        break

    if choice == "1":
        print(f"mod = {mod}")
        print(f"M = {M}")
        print(f"ciphertext = {ciphertext.hex()}")
    elif choice == "2":
        if hints_used >= MAX_HINTS:
            print("No more hints")
            continue
        a = [secrets.randbelow(mod - 1) + 1 for _ in range(4)]
        val = (sum(coeff * t for coeff, t in zip(a, T)) + b) % mod
        hint = (val >> min) & mask
        print(f"a = {a}")
        print(f"hint = {hint}")
        hints_used += 1
    elif choice == "3":
        break
    else:
        print("Invalid choice")
