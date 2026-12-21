import base64, json, struct, requests
from Crypto.Cipher import AES
from Crypto.Util import Counter

def b64d(s):
    s += '=' * (-len(s) % 4)
    return base64.urlsafe_b64decode(s)

def to_a32(b):
    if len(b) % 4:
        b += b'\0' * (4 - len(b) % 4)
    return list(struct.unpack('>%dI' % (len(b) // 4), b))

def a32_to_str(a):
    return struct.pack('>%dI' % len(a), *a)

url = 'https://mega.nz/file/cQsiCAxK#YyVblg1Vx-eLF8qp2ShbXLDTb9RTjYCKFPQb0yc0Fvs'
handle = url.split('/file/')[1].split('#')[0]
fk = to_a32(b64d(url.split('#')[1]))

info = requests.post(
    'https://g.api.mega.co.nz/cs?id=1&n=' + handle,
    json=[{"a": "g", "g": 1, "p": handle}],
    timeout=30,
).json()[0]

size = info['s']

# XOR the two halves of the key
k = (fk[0] ^ fk[4], fk[1] ^ fk[5],
     fk[2] ^ fk[6], fk[3] ^ fk[7])
iv = fk[4:6] + [0, 0]

# Decrypt attributes: MEGA{"c":"...","n":"capture.pcap"}
attr = AES.new(a32_to_str(list(k)), AES.MODE_CBC,
               b'\0' * 16).decrypt(b64d(info['at']))
attr = attr.rstrip(b'\0')
attrs = json.loads(attr[4:])
print(attrs)  # {'c': '...', 'n': 'capture.pcap'}

# Download the encrypted content and decrypt it
data = requests.get(info['g'], timeout=60).content
counter = Counter.new(128, initial_value=((iv[0] << 32) + iv[1]) << 64)
plain = AES.new(a32_to_str(list(k)), AES.MODE_CTR,
                counter=counter).decrypt(data[:size])

open(attrs['n'], 'wb').write(plain)
