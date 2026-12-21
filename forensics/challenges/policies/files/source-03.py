from Crypto.Cipher import AES
import base64

cp = "p0W3Om4YaoyoZ6NlfNGsVZAxeYn2fu+XpZ9Y1TwA5PP4+WeWULt7Qg6GZqt7HLLRM/4TBjgPoM1y86jqB4pG5RlVDJveCw1+laMNXE3xaEk"
data = base64.b64decode(cp + "=" * ((4 - len(cp) % 4) % 4))

key = bytes.fromhex(
    "4e9906e8fcb66cc9faf49310620ffee8f496e806cc057990209b09a433b66c1b"
)
pt = AES.new(key, AES.MODE_CBC, b"\x00" * 16).decrypt(data)
# le clair est du UTF-16LE avec un padding PKCS#7 (16 octets de 0x10 ici)
pt = pt[:-pt[-1]]
print(pt.decode("utf-16-le"))
# 6VocjlW5DAldrgK8h6JyuD-jw_tlsOvK
