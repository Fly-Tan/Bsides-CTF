import sim,struct,time,sys
b=open('checkpoint.bin','rb').read()
vals=struct.unpack_from('<20H',b,0x80)
TGT={(r,c) for r,v in enumerate(vals) for c in range(10) if v>>c&1}
TYPES=[0,1,5,3,4,6,2,3,0,6,2,5,4,1,6,2,5,4,0,3,1,5,2,4,3,1,6,0,3,0]
H,W=20,10

def key(board,lines):
    return (tuple(tuple(r) for r in board),lines)

def dfs(k,board,lines,acts,seen,t0,deadline):
    if k==10:
        cells={(r,c) for r in range(H) for c in range(W) if board[r][c]}
        if cells==TGT:
            return acts
        return None
    if time.time()>deadline: return None
    t=TYPES[k]
    # try all rotations and x, prefer placements whose cells match target
    cands=[]
    for rot in range(4):
        for x in range(10):
            res=sim.place(board,t,rot,x)
            if res is None: continue
            nb,ln,cc=res
            nl=lines+ln
            # cells after k+1 pieces = 4*(k+1)-10*nl
            expect=4*(k+1)-10*nl
            cells=sum(sum(r) for r in nb)
            if cells!=expect: continue
            kk=(tuple(tuple(r) for r in nb),nl)
            if kk in seen: continue
            cands.append((rot,x,nb,nl))
    # score by overlap with target (rows shifted by remaining clears)
    rem=3-lines
    def sc(c):
        rot,x,nb,nl=c
        ov=0; bad=0
        sh=3-nl  # max future shift
        for r in range(H):
            for col in range(W):
                if nb[r][col]:
                    if (r,col) in TGT: ov+=4
                    elif (r+sh,col) in TGT: ov+=2
                    else: bad+=1
        return ov-bad*3
    cands.sort(key=sc,reverse=True)
    for rot,x,nb,nl in cands:
        kk=(tuple(tuple(r) for r in nb),nl)
        seen.add(kk)
        r=dfs(k+1,nb,nl,acts+[(rot,x)],seen,t0,deadline)
        if r: return r
    return None

if __name__=='__main__':
    deadline=time.time()+float(sys.argv[1]) if len(sys.argv)>1 else time.time()+300
    board=[[0]*W for _ in range(H)]
    seen=set()
    r=dfs(0,board,0,[],seen,time.time(),deadline)
    print('RESULT',r,'seen',len(seen))
    if r: open('found1.replay','w').write(''.join(f'{i} {rr} {x}\n' for i,(rr,x) in enumerate(r)))
