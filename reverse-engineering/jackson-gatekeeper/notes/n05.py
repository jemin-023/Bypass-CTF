import numpy as np, random
from collections import Counter
def solve(j):
    n=j['evidence'][0]['json']; V=n['nodes']; N=len(V)
    perm=[]
    for s in range(N):
        c=Counter()
        for can,ex in n['label_calibration']:
            if ex[s] in can and can.count(ex[s])==1: c[can.index(ex[s])]+=1
        (v,k),=c.most_common(1); assert k>=len(n['label_calibration'])-2
        perm.append(v)
    assert sorted(perm)==list(range(N))
    P=np.array([t['probe'] for t in n['probe_tests']],float)
    meas=np.array([t['measured'] for t in n['probe_tests']],float)
    T=len(P); K=n['max_corrupt_per_channel']
    adj=np.zeros((N,N),int); rng=random.Random(5)
    for s in range(N):
        v=perm[s]; y=meas[:,s]; sols=set()
        for it in range(3000):
            idx=rng.sample(range(T),N+3)
            x=np.linalg.lstsq(P[idx],y[idx],rcond=None)[0]; xr=np.rint(x)
            if np.abs(x-xr).max()>1e-6 or not set(xr)<= {0,1}: continue
            if xr[v]!=0: continue
            if (P@xr!=y).sum()<=K: sols.add(tuple(int(a) for a in xr))
            if len(sols) and it>300: break
        assert len(sols)==1,(s,sols)
        adj[v]=sols.pop()
    assert (adj==adj.T).all()
    E=[f'{V[a]}>{V[b]}' for a in range(N) for b in range(a+1,N) if adj[a,b]]
    return ','.join(sorted(E))+'|'+','.join(map(str,perm))
