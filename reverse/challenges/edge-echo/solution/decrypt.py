import struct, sys
data = open(r"C:/Chrome Downloads/edge_echo.exe","rb").read()
# PE parse
pe_off = struct.unpack_from("<I", data, 0x3c)[0]
nsec = struct.unpack_from("<H", data, pe_off+6)[0]
opt_size = struct.unpack_from("<H", data, pe_off+20)[0]
sec_off = pe_off + 24 + opt_size
sections=[]
for i in range(nsec):
    o = sec_off + i*40
    name = data[o:o+8].rstrip(b"\0").decode()
    vsize, vaddr, rsize, roff = struct.unpack_from("<IIII", data, o+8)
    sections.append((name, vaddr, vsize, roff, rsize))
    print(name, hex(vaddr), hex(vsize), hex(roff), hex(rsize))
def rva2off(rva):
    for name, va, vs, ro, rs in sections:
        if va <= rva < va+max(vs,rs):
            return ro + (rva-va)
    return None
rva=0x2030
off=rva2off(rva)
enc = data[off:off+0x51e0]
key = 0x72
dec = bytes(b ^ key for b in enc)
open("shellcode.bin","wb").write(dec)
print("first bytes:", dec[:64].hex())
print("header at 0x2020:", data[rva2off(0x2020):rva2off(0x2020)+16].hex())
# print target process string
p = rva2off(0x7220)
print("procname at 0x7220:", data[p:p+64].split(b'\0')[0])
# strings in dec
import re
strs = re.findall(rb'[\x20-\x7e]{4,}', dec)
print("num strings:", len(strs))
for s in strs[:120]:
    print(s.decode(errors='replace'))
