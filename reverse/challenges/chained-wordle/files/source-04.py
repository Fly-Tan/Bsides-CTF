def decrypt_chunk(data, off, size, seed):
    out = bytearray()
    for i in range(size):
        seed ^= (seed << 13) & 0xffffffff
        seed ^= seed >> 17
        seed ^= (seed << 5) & 0xffffffff
        seed &= 0xffffffff
        al = data[off + i]
        al = ((al >> 3) | (al << 5)) & 0xff
        out.append((((al - i) & 0xffffffff) ^ seed) & 0xff)
    return bytes(out)
