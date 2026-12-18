from fpylll import IntegerMatrix, LLL
import re
txt=open('/root/uploads/wb-agentserver-5fd3d550-9bed-4125-a91c-7e81f8fc1e37-uploads-1797603/output.txt').read()
xs=[int(x) for x in re.findall(r'\d+', txt)]
print('n=',len(xs),'bits', [x.bit_length() for x in xs][:3])
rho=128
t=len(xs)
M=IntegerMatrix(t,t)
M[0,0]=1<<(rho+1)
for i in range(t-1):
    M[0,i+1]=xs[i+1]
    M[i+1,i+1]=-xs[0]
LLL.reduction(M)
for row in range(min(3,t)):
    v=[M[row,j] for j in range(t)]
    print('row',row,'v0 bits',abs(v[0]).bit_length(),'v0 % 2^129', v[0] % (1<<(rho+1)))
    if v[0] % (1<<(rho+1))==0:
        q0=v[0]//(1<<(rho+1))
        r0=xs[0]%q0
        a=(xs[0]-r0)//q0
        print('q0 bits',q0.bit_length(),'r0 bits',r0.bit_length(),'a bits',a.bit_length())
        ok=all((x%a)<(1<<128) for x in xs)
        print('verify',ok,[x%a for x in xs][:5])
        if ok:
            b=a.to_bytes((a.bit_length()+7)//8,'big')
            print(b)
