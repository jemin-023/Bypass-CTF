import numpy as np, random
def solve(j):
    p=j['evidence'][0]['json']; W=p['width']; H=p['height']; N=W*H
    base=[];rhs=[]
    for r in range(H):
        v=[0]*N
        for c in range(W): v[r*W+c]=1
        base.append(v); rhs.append(p['row_totals'][r])
    for c in range(W):
        v=[0]*N
        for r in range(H): v[r*W+c]=1
        base.append(v); rhs.append(p['column_totals'][c])
    ms=p['measurements']; F=p['faults']
    A=np.array([m['mask'] for m in ms],float); b=np.array([m['reading'] for m in ms],float)
    rng=random.Random(1); found=set()
    for it in range(20000):
        idx=rng.sample(range(len(ms)),30)
        M=np.vstack([np.array(base,float),A[idx]]); y=np.concatenate([rhs,b[idx]])
        if np.linalg.matrix_rank(M)<N: continue
        x=np.linalg.lstsq(M,y,rcond=None)[0]; xr=np.rint(x)
        if np.abs(x-xr).max()>1e-6 or xr.min()<0 or xr.max()>p['max_cell']: continue
        if not np.allclose(np.array(base)@xr,rhs): continue
        bad=[ms[i]['id'] for i in range(len(ms)) if A[i]@xr!=b[i]]
        if len(bad)==F:
            found.add((''.join(str(int(v)) for v in xr),tuple(sorted(bad))))
            if it>2000: break
    assert len(found)==1, found
    g,bad=found.pop()
    return g+'|'+','.join(bad)
