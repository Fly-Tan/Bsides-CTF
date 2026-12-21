import subprocess,re,itertools,sys,time,os,threading
from concurrent.futures import ThreadPoolExecutor

TARGETS=[]
import struct
b=open('checkpoint.bin','rb').read()
for k in range(3):
    vals=struct.unpack_from('<20H',b,0x80+k*40)
    cells={(r,c) for r,v in enumerate(vals) for c in range(10) if v>>c&1}
    TARGETS.append(cells)

def query(args):
    acts,k=args
    aa=list(acts)+[(0,0)]*(30-k)
    path=f'/tmp/replay_{os.getpid()}_{threading.get_ident()}.txt'
    open(path,'w').write(''.join(f'{i} {r} {x}\n' for i,(r,x) in enumerate(aa)))
    out=subprocess.run([f'./oracle{k}.elf','--replay',path],capture_output=True,text=True,timeout=5).stdout
    m=re.search(r'pieces=(\d+) score=(\d+) lines_total=(\d+) combo=(-?\d+)\nboard:\n(.*)',out,re.S)
    if not m: return None
    rows=[l for l in m.group(5).splitlines() if l]
    cells={(ri,ci) for ri,row in enumerate(rows) for ci,c in enumerate(row) if c=='#'}
    return (list(acts),cells,int(m.group(2)),int(m.group(3)),int(m.group(4)),int(m.group(1)))

def heur(cells,score,lines,target,maxlines):
    ov=len(cells&target); ex=len(cells-target)
    h=20-min((r for r,c in cells),default=20)
    high=sum(1 for r,c in cells if r<16)
    return ov*30 - ex*8 - high*12 + min(lines,maxlines)*80 + min(score,350)*0.08

def search_segment(start_acts, kstart, kend, target, maxscore, maxlines, beam=80):
    # start_acts: actions for pieces before kstart (length kstart)
    beam_states=[(list(start_acts),set(),0,0,0)]
    for k in range(kstart+1,kend+1):
        jobs=[]
        for st in beam_states:
            for rot in range(4):
                for x in range(10):
                    jobs.append((st[0]+[(rot,x)],k))
        t=time.time()
        with ThreadPoolExecutor(max_workers=12) as ex:
            results=list(ex.map(query,jobs))
        results=[r for r in results if r and r[5]==k]
        scored=sorted(results,key=lambda r:heur(r[1],r[2],r[3],target,maxlines),reverse=True)
        beam_states=[(r[0],r[1],r[2],r[3],r[4]) for r in scored[:beam]]
        best=scored[0]
        print(f'k={k} results={len(results)} best h={heur(best[1],best[2],best[3],target,maxlines):.1f} ov={len(best[1]&target)} ex={len(best[1]-target)} score={best[2]} lines={best[3]} t={time.time()-t:.1f}s',flush=True)
    return beam_states

if __name__=='__main__':
    states=search_segment([],0,10,TARGETS[0],350,3,beam=int(sys.argv[1]) if len(sys.argv)>1 else 60)
    import pickle
    pickle.dump(states,open('beam10.pkl','wb'))
    for s in states[:10]:
        print('CAND',s[0],s[2],s[3],s[4],'match',s[1]==TARGETS[0])
