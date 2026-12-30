import sys;sys.path.insert(0,'/root')
from lib import *
import numpy as np
from itertools import combinations
from functools import lru_cache
o=load(3,0,'partition.json');print({k:v for k,v in o.items() if k!='edges'})
n=o['vertices'];L=np.array([1|sum(1<<i for i in c) for c in combinations(range(1,n),o['left_size']-1)],dtype=np.int64)
gk=[k for k in o if 'quota' in k or 'group' in k][0]
for g in o[gk]:
    vs,q=(g if isinstance(g,list) else (g.get('vertices'),g['left_count']))
    L=L[sum((L>>v)&1 for v in vs)==q]
c=sum(w*(((L>>a)^(L>>b))&1) for a,b,w in o['edges']);m=c.min()
best=min([i for i in range(n) if x>>i&1] for x in map(int,L[c==m]))
r=f"{m}|"+','.join(map(str,best));print(len(L),(c==m).sum(),r)
o=load(3,1,'cargo.json');w=o['weights'];C=o['capacity'];N=len(w);bad=[0]*N
for a,b in o['incompatibilities']: bad[a]|=1<<b;bad[b]|=1<<a
def sub(rem):
    f=(rem&-rem).bit_length()-1;out=[]
    def go(cur,mask,s,i):
        out.append((tuple(cur),mask))
        for j in range(i,N):
            if rem>>j&1 and s+w[j]<=C and not bad[j]&mask: go(cur+[j],mask|1<<j,s+w[j],j+1)
    go([f],1<<f,w[f],f+1);return out
@lru_cache(None)
def best(rem):
    if not rem: return (0,())
    r=None
    for t,m in sub(rem):
        k,v=best(rem&~m);c=(k+1,(t,)+v)
        if r is None or c<r:r=c
    return r
k,v=best((1<<N)-1);r2=f"{k}|"+';'.join(','.join(map(str,t)) for t in v);print(r2)
save(3,[r,r2])
