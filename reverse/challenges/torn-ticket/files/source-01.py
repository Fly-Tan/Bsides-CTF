# return_addresses is the sequence recovered from the core dump.
return_addresses = [...]

mapping = {0x4011e1: "0", 0x4011f5: "1"}
bits = "".join(mapping[a] for a in return_addresses)

assert len(bits) == 200
raw = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
print(raw.decode())
