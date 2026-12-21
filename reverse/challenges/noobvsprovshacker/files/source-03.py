def unpack_indices(data, bits, count):
    per_long = 64 // bits
    mask = (1 << bits) - 1
    out = []

    for value in data:
        value &= (1 << 64) - 1
        for j in range(per_long):
            if len(out) >= count:
                break
            out.append((value >> (j * bits)) & mask)
        if len(out) >= count:
            break

    return out
