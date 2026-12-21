import struct, zlib
z = open("Zippet2.zip", "rb").read()

sig, ver, flags, method, mt, md, crc, cs_local, us, fnlen, exlen = \
    struct.unpack("<IHHHHHIIIHH", z[:30])
data_start = 30 + fnlen + exlen
print(hex(method), cs_local, data_start)
# 0x8 16219 38

eocd = z.rfind(b"PK\x05\x06")
cd_size, cd_off = struct.unpack_from("<II", z, eocd + 12)
cd = z[cd_off:cd_off+cd_size]
cs_central = struct.unpack_from("<I", cd, 20)[0]
print(cs_central, cd_off)
# 16172 16257
