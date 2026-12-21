import struct

# (register, value) pairs taken from the fc16 requests above
writes = {
    4116: [22376],
    4124: [24400, 27747],
    4126: [32000],
    4100: [31568, 12395],
    4114: [27681, 8543],
    4112: [27999, 13420],
    4102: [13165, 20334, 24423],
    4098: [24931, 29798],
    4107: [24387, 13428],
    4096: [16748, 28776],
    4117: [13428, 24436, 26675],
    4105: [12404, 21556],
    4120: [24392, 13164, 27743],
    4123: [12627],
    4109: [25448, 24404, 26675],
}

regs = {}
for start, words in writes.items():
    for i, word in enumerate(words):
        regs[start + i] = word

lo, hi = min(regs), max(regs)
data = b''.join(struct.pack('>H', regs[reg]) for reg in range(lo, hi + 1))

print(repr(data))
print(data.split(b'\0')[0].decode())
