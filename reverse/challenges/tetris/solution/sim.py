import json
MASKS={int(k):{int(r):[tuple(c) for c in v] for r,v in d.items()} for k,d in json.load(open('masks.json')).items()}
H,W=20,10
def place(board, typ, rot, x):
    cells=MASKS[typ][rot]
    w=max(c for r,c in cells)+1
    if x+w>W: return None
    maxr=max(r for r,c in cells)
    # drop: find largest bottom row such that all cells fit
    # mask row 0 = top of piece, row maxr = bottom
    for bottom in range(H-1, maxr-1, -1):
        ok=True
        cc=[]
        for r,c in cells:
            br=bottom-maxr+r
            if br<0: ok=False; break
            if board[br][x+c]: ok=False; break
            cc.append((br,x+c))
        if ok:
            nb=[list(row) for row in board]
            for br,bc in cc: nb[br][bc]=1
            full=[i for i,row in enumerate(nb) if all(row)]
            for i in full: del nb[i]; nb.insert(0,[0]*W)
            return nb,len(full),cc
    return None
def height(board):
    for i,row in enumerate(board):
        if any(row): return H-i
    return 0
def holes(board):
    h=0; started=False
    for i,row in enumerate(board):
        if any(row): started=True
        if started: h+=sum(1 for c in row if not c)
    return h
def greedy(types):
    board=[[0]*W for _ in range(H)]
    acts=[]
    for t in types:
        best=None
        for rot in range(4):
            for x in range(W):
                res=place(board,t,rot,x)
                if res is None: continue
                nb,ln,cc=res
                score=ln*100 - height(nb)*10 - holes(nb)*4
                if best is None or score>best[0]: best=(score,rot,x,nb)
        if best is None: return acts,False
        acts.append((best[1],best[2])); board=best[3]
    return acts,True
