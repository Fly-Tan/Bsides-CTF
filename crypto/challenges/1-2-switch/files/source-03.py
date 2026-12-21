from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from pathlib import Path

key = bytes.fromhex(
    "48b1cd290dd9ce282d71aa55aef161f0dd06420dec0db9ab07dd5afe9a79c42b"
)
ciphertext = Path("ciphertext.bin").read_bytes()
plaintext = unpad(AES.new(key, AES.MODE_ECB).decrypt(ciphertext), 16)
print(plaintext.decode())
