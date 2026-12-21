from fpylll import IntegerMatrix, LLL
from Crypto.Util.number import bytes_to_long, long_to_bytes
import sympy, time, re

def poly_mul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b): r[i+j]+=x*y
    return r
def poly_pow(a,e):
    r=[1]
    for _ in range(e): r=poly_mul(r,a)
    return r

def coppersmith(f,n,X,m=20,t=0):
    d=len(f)-1; polys=[]
    for i in range(m):
        fi=poly_pow(f,i); nm=n**(m-i)
        for j in range(d): polys.append([0]*j+[c*nm for c in fi])
    fm=poly_pow(f,m)
    for i in range(t): polys.append([0]*i+fm[:])
    dim=len(polys); B=IntegerMatrix(dim,dim)
    for r,g in enumerate(polys):
        for k,c in enumerate(g):
            if k<dim: B[r,k]=int(c)*(X**k)
    print('  LLL dim',dim,'...',flush=True)
    t0=time.time(); LLL.reduction(B); print('  LLL time',round(time.time()-t0,1),flush=True)
    x=sympy.Symbol('x'); ps=[]
    for r in range(dim):
        co=[B[r,k]//(X**k) for k in range(dim)]
        while co and co[-1]==0: co.pop()
        if co: ps.append(sum(c*x**k for k,c in enumerate(co)))
    # gcd of all rows
    g=ps[0]
    for p in ps[1:]:
        g=sympy.gcd(g,p)
        dg=sympy.Poly(g,x).degree()
        if dg<=2: break
    print('  gcd degree',sympy.Poly(g,x).degree(),flush=True)
    roots=sympy.Poly(g,x).ground_roots()
    return roots

vals={}
for line in open('/workspace/zucker/output.txt'):
    if '=' in line:
        k,v=line.split('='); vals[k.strip()]=int(v.strip())
n1,c1=vals['n'],vals['c']

P=bytes_to_long(b'shellmates{')
for L in [44,45,46]:
    print('=== flag length',L,flush=True)
    A=P<<(8*(L-11)+64)
    X=1<<(8*L-24)
    print('  X bits',X.bit_length(),flush=True)
    f=[(A**3-c1)%n1,(3*A*A)%n1,(3*A)%n1,1]
    roots=coppersmith(f,n1,X,m=20,t=0)
    print('  roots',roots,flush=True)
    for k in roots:
        x0=int(k)
        y=A+x0
        if pow(y,3,n1)==c1:
            flag=long_to_bytes(y>>64)
            print('  FLAG:',flag,flush=True)
            if flag.startswith(b'shellmates{'):
                raise SystemExit
