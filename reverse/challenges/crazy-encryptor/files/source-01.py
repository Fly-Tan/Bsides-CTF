from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from pathlib import Path

key = b"Sup3rS3cretK3y!!"
ct = Path("encrypted.bin").read_bytes()
pt = AES.new(key, AES.MODE_ECB).decrypt(ct)
try:
    pt = unpad(pt, 16)
except ValueError:
    pass
print(pt)
