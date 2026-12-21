k = ((31 * i) & 0xff) ^ seed
for j in range(len(payload)):
    payload[j] ^= k
    k = (k * 13 + 0x5b) & 0xff
