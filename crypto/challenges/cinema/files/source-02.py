from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from pathlib import Path

key = bytes.fromhex("72616f75663037000000000000000000")
iv  = bytes.fromhex("0978923e613a8304c6c39bef4e2dd373")

raw = Path("phase1/raouf_cbc.bmp").read_bytes()
plain_pixels = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(raw[54:]), 16)
