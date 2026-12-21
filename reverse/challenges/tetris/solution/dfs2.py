import subprocess,re,struct,time,os,threading,sys
from concurrent.futures import ThreadPoolExecutor
b=open('checkpoint.bin','rb').read()
vals=struct.unpack_from('<20H',b,0x80)
TGT={(r,c) for r,v in enumerate(vals) for c in range(10) if v>>c&1}
def query(args):
    acts,k=args
    aa=list(acts)+[(0,0)]*(30-k)
    path=f'/tmp/q2_{os.getpid()}_{threading.get_ident()}.txt'
    open(path,'w').write(''.join(f'{i} {r} {x}\n' for i,(r,x) in enumerate(aa)))
    out=subprocess.run([f'./oracle{k}.elf','--replay',path],capture_output=True,text=True,timeout=5).stdout
    m=re.search(r'pieces=(\d+) score=(\d+) lines_total=(\d+) combo=(-?\d+)\nboard:\n(.*)',out,re.S)
    if not m: return None
    rows=[l for l in m.group(5).splitlines() if l]
    cells={(ri,ci) for ri,row in enumerate(rows) for ci,c in enumerate(row) if c=='#'}
    return (list(acts),cells,int(m.group(2)),int(m.group(3)),int(m.group(4)),int(m.group(1)))
def ok(k,cells,score,lines,combo):
    if k<=7:
        if lines!=0: return False
        if any(r<17 for r,c in cells): return False
    elif k==8:
        if lines!=1: return False
    elif k==9:
        if lines!=2: return False
    else:
        if lines!=3 or score!=350 or combo!=2: return False
    return True
seen=set(); t0=time.time(); nodes=[0]
def dfs(k,acts):
    if k==10: return acts
    jobs=[(acts+[(rot,x)],k+1) for rot in range(4) for x in range(10)]
    with ThreadPoolExecutor(max_workers=12) as ex: res=list(ex.map(query,jobs))
    cands=[]
    for r in res:
        if r is None or r[5]!=k+1: continue
        if not ok(k+1,r[1],r[2],r[3],r[4]): continue
        key=(k+1,frozenset(r[1]),r[2],r[3],r[4])
        if key in seen: continue
        seen.add(key); cands.append((r[0],r[1],r[2],r[3],r[4]))
    nodes[0]+=len(cands)
    if cands and (k<4 or k>=7): print(f'k={k+1} cands={len(cands)} seen={len(seen)} t={time.time()-t0:.0f}s',flush=True)
    # prefer more cells matching target for k<=7
    cands.sort(key=lambda s:-len(s[1]&TGT) if k+1<=7 else -len(s[1]&TGT))
    for c in cands:
        r=dfs(k+1,c[0])
        if r: return r
    return None
if __name__=='__main__':
    timeout=int(sys.argv[1]) if len(sys.argv)>1 else 300
    r=dfs(0,[])
    print('RESULT',r,'nodes',nodes[0],'time',time.time()-t0)
    if r: open('found1.replay','w').write(''.join(f'{i} {rr} {x}\n' for i,(rr,x) in enumerate(r)))
