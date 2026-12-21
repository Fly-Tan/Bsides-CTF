from Crypto.Hash import keccak

enc = int('1c1aa3904c1f8735a61e5bbfa63fc4cd023813439c25280d6f1366e24112dccc', 16)
hashed = bytes.fromhex('64f1e50dc595df8beb7ba7bde64a40c3fdf604a1795a21245e1475ef75032941')

for k in range(1 << 16):
    flag = (enc ^ k).to_bytes(32, 'big')
    h = keccak.new(digest_bits=256); h.update(flag)
    if h.digest() == hashed:
        print(hex(k), flag.hex())
        break
