dec = open("shellcode.bin","rb").read()
def ror8(v,n): return ((v>>n)|(v<<(8-n)))&0xff
state = int.from_bytes(dec[0x51a8:0x51ac],'little')
print("initial state:", hex(state), dec[0x51a8:0x51ac].hex())
out=bytearray()
for i in range(0x2e):
    state ^= (state << 13) & 0xffffffff
    state ^= (state >> 17)
    state ^= (state << 5) & 0xffffffff
    state &= 0xffffffff
    b = dec[0x51ac+i]
    b = ror8(b,3)
    b = (b - i) & 0xff
    b ^= (state & 0xff)
    out.append(b)
print("out hex:", out.hex())
print("key (13):", out[:13], out[:13].hex())
print("rest (33):", out[13:], out[13:].hex())
try:
    print("rest ascii:", out[13:].decode('latin1'))
except Exception as e: print(e)
