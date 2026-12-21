import socket, re, json
from fpylll import IntegerMatrix, LLL

HOST='localhost'
PORT=11338
mod=2**127-1
D=[43,52,61,70]
mn=31; mx=37
mask=(1<<(127-mn-mx))-1

def recv_until(s, marker=b'> '):
    data=b''
    while marker not in data:
        chunk=s.recv(4096)
        if not chunk: break
        data+=chunk
    return data

s=socket.create_connection((HOST,PORT),timeout=10)
recv_until(s)
s.sendall(b'1\n')
out=recv_until(s).decode()
mod_s=int(re.search(r'mod = (\d+)',out).group(1))
assert mod_s==mod
M=eval(re.search(r'M = (\[\[.*?\]\])',out).group(1))
ct_hex=re.search(r'ciphertext = ([0-9a-f]+)',out).group(1)
print("M=",M)
print("ct len",len(ct_hex)//2)

hints=[]
for i in range(5):
    s.sendall(b'2\n')
    out=recv_until(s).decode()
    m=re.search(r'a = \[([^\]]+)\]',out)
    h=re.search(r'hint = (\d+)',out)
    a=[int(x) for x in m.group(1).split(',')]
    hints.append((a,int(h.group(1))))
    print("hint",i,h.group(1))

# compute c_i = M^T a_i mod mod
cs=[]; ys=[]
for a,h in hints:
    c=[sum(M[k][j]*a[k] for k in range(4))%mod for j in range(4)]
    cs.append(c)
    ys.append((h<<68)%mod)
A=[[ (cs[i][j]*(1<<37))%mod for j in range(4)] for i in range(5)]
Drows=[]; C=[]
for i in range(1,5):
    Drows.append([ (A[i][j]-A[0][j])%mod for j in range(4)])
    C.append((ys[i]-ys[0])%mod)

wW=[1<<(70-d) for d in D]
wE=[4]*4
B=[[0]*8 for _ in range(8)]
for j in range(4):
    B[j][j]=wW[j]
    for i in range(4):
        B[j][4+i]=wE[i]*Drows[i][j]
for i in range(4):
    B[4+i][4+i]=mod*wE[i]
t=[0]*4+[wE[i]*C[i] for i in range(4)]

def check_W(Wc):
    if not all(0<=Wc[j]<(1<<D[j]) for j in range(4)): return False
    # check difference equations: D_i W - C_i mod p should be small E_i in (-2^68,2^68)
    for i in range(4):
        val=(sum(Drows[i][j]*Wc[j] for j in range(4)) - C[i]) % mod
        if val >= mod//2: val -= mod
        if abs(val) >= (1<<68): return False
    return True

Wsol=None
for Mscale in [1<<69,1<<70,1<<68,1<<71,1<<72,1<<67]:
    Mat=IntegerMatrix(9,9)
    for i in range(8):
        for j in range(8): Mat[i,j]=B[i][j]
        Mat[i,8]=0
    for j in range(8): Mat[8,j]=-t[j]
    Mat[8,8]=Mscale
    LLL.reduction(Mat)
    # first check rows with last coordinate = +-Mscale
    for r in range(9):
        last=Mat[r,8]
        if abs(last)!=Mscale: continue
        sgn=1 if last==Mscale else -1
        vec=[sgn*Mat[r,j] for j in range(8)]
        if any(vec[j]%wW[j] for j in range(4)): continue
        Wc=[vec[j]//wW[j] for j in range(4)]
        if check_W(Wc):
            Wsol=Wc; print("FOUND at scale",Mscale,"row",r); break
    if Wsol: break
    # Also check small combinations of first few reduced rows with last coord 0? skip for now

if not Wsol:
    print("FAILED to find W")
    raise SystemExit

print("W=",Wsol)
secret=sum(Wsol[i]<<sum(D[:i]) for i in range(4))
json.dump({'W':Wsol,'secret':secret,'ct':ct_hex}, open('/workspace/castamere/solution.json','w'))
print("secret=",secret)
