dec2 = zlib.decompressobj(-15, zdict=data_bin[-32768:])
msg = dec2.decompress(hidden)
print(msg)
# b'furyyzngrf{A0J_Z4LO3_H_XA0J_Z00E3_4O0H7_M1C_S1Y35}'
