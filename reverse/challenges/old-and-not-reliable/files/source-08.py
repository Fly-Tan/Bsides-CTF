key = pix[0x3e0:0x3f0]
length = pix[0x400] | (pix[0x401] << 8) | (pix[0x402] << 16)
enc = pix[0x404:0x404+length]
# AES-CTR with "ARIM-LDR" + big-endian counter blocks
