postmark = b"POST"
print_order = [2, 0, 3, 1]
filed_label = ...   # 24 bytes extracted from the handout

flag = bytearray(24)
for i in range(0, 24, 4):
    for j, idx in enumerate(print_order):
        flag[i + idx] = filed_label[i + j] ^ postmark[idx]

print(flag.decode())
