import socket, hashlib, re, time, numpy as np

HOST = 'localhost'
PORT = 11337

s = socket.create_connection((HOST, PORT), timeout=15)
s.settimeout(15)
buf = b''
while b'card 0 > ' not in buf:
    c = s.recv(4096)
    if not c: break
    buf += c
print(buf.decode(errors='replace').strip(), flush=True)
salt = bytes.fromhex(re.search(rb'salt = ([0-9a-f]+)', buf).group(1).decode())
print('salt =', salt.hex(), flush=True)

N, t = 1 << 23, 22
mask = (1 << t) - 1
t0 = time.time()
hs = np.empty(N, dtype=np.uint64)
for i in range(N):
    hs[i] = int.from_bytes(hashlib.sha256(salt + i.to_bytes(4, 'big')).digest()[:8], 'big')
keys = hs & np.uint64(mask)
order = np.argsort(keys, kind='stable')
S, K, I = hs[order], keys[order], order.astype(np.uint32)
parts_x, parts_i, parts_j = [], [], []
for d in range(1, 25):
    m = K[:-d] == K[d:]
    if m.any():
        parts_x.append(S[:-d][m] ^ S[d:][m])
        parts_i.append(I[:-d][m]); parts_j.append(I[d:][m])
px = np.concatenate(parts_x); pi = np.concatenate(parts_i); pj = np.concatenate(parts_j)
o2 = np.argsort(px, kind='stable')
sx, si, sj = px[o2], pi[o2], pj[o2]
pos = np.nonzero(sx[1:] == sx[:-1])[0]
quad = None
for p in pos:
    q = {int(si[p]), int(sj[p]), int(si[p+1]), int(sj[p+1])}
    if len(q) == 4:
        quad = sorted(q); break
print('found quad', quad, 'time', round(time.time()-t0,2), flush=True)
assert quad is not None

vals = [int.from_bytes(hashlib.sha256(salt + i.to_bytes(4,'big')).digest()[:8],'big') for i in quad]
print('verify xor', vals[0]^vals[1]^vals[2]^vals[3], 'distinct', len(set(vals)), flush=True)
assert vals[0]^vals[1]^vals[2]^vals[3] == 0 and len(set(vals)) == 4

payload = ''.join(f"{i.to_bytes(4,'big').hex()}\n" for i in quad).encode()
s.sendall(payload)
out = b''
s.settimeout(10)
try:
    while True:
        c = s.recv(4096)
        if not c: break
        out += c
except socket.timeout:
    pass
print(out.decode(errors='replace'))
