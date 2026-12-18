ct = bytes.fromhex("722fd668975de4cd80b04fbff2b4e3ddb3de0b4c3560af936fe0ff0f208bfae075")
key = b"3dg3_3ch0_k3y"
def rc4(key, data):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xff
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = bytearray()
    for c in data:
        i = (i + 1) & 0xff
        j = (j + S[i]) & 0xff
        S[i], S[j] = S[j], S[i]
        k = S[(S[i] + S[j]) & 0xff]
        out.append(c ^ k)
    return bytes(out)
pt = rc4(key, ct)
print(pt)
print(pt.hex())
print(pt.decode('latin1'))
