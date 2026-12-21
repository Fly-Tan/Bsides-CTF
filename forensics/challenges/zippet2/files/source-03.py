dec = zlib.decompressobj(-15)
data_bin = dec.decompress(z[data_start:data_start+cs_local])
print(len(data_bin))       # 16384
print(len(dec.unused_data))# 47
print(dec.unused_data.hex())
# 03ce6803272280cb67806b9e809d1ca02dc06d29c0d127e03e50e0be046032063692809d50e01c0968cb3b68f21e00
