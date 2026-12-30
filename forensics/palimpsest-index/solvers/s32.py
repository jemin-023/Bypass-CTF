import sys;sys.path.insert(0,'/root')
from lib import *
from functools import lru_cache
from collections import defaultdict
from itertools import combinations
from fractions import Fraction as Fr
o=load(32,0,'itinerary.json');print({k:v for k,v in o.items() if k!='costs'});C=o['costs'];n=len(C);pre=[0]*n
for a,b in o['precedence']: pre[b]|=1<<a
@lru_cache(None)
def f(m,u):
    if m==(1<<n)-1: return (0,(u,)) if u==n-1 else None
    if u==n-1: return None
    b=None
    for v in range(n):
        if not m>>v&1 and C[u][v] is not None and pre[v]&~m==0:
            r=f(m|1<<v,v)
            if r: 
                c=(r[0]+C[u][v],(u,)+r[1])
                if b is None or c<b: b=c
    return b
v=f(1,0);r=f"{v[0]}|"+','.join(map(str,v[1]));print(r)
o=load(32,1);print({k:v for k,v in o.items() if k!='tie_points'});g=defaultdict(list);M={}
for c,t,y in o['tie_points']: g[c].append((t,y))
for c,P in g.items():
    b=(0,)
    for (x1,y1),(x2,y2),(x3,y3) in combinations(P,3):
        if len({x1,x2,x3})<3: continue
        d1=Fr(y2-y1,x2-x1);d2=Fr(y3-y2,x3-x2);a=(d2-d1)/(x3-x1)
        if a.denominator>1 or a<=0: continue
        B_=d1-a*(x1+x2);k=y1-a*x1*x1-B_*x1
        if B_.denominator>1: continue
        s=sum(a*x*x+B_*x+k==y for x,y in P);b=max(b,(s,int(a),int(B_),int(k)))
    print(c,b,len(P));M[c]=b[1:]
out=[]
tg=[v for k,v in o.items() if k!='tie_points' and isinstance(v,list)][0]
for c,y in tg:
    a,b,k=M[c];s=[t for t in range(100000) if a*t*t+b*t+k==y];assert len(s)==1,(c,y,s);out.append(s[0])
r2=','.join(map(str,out));print(r2,chk(o,r2) if 'answer_sha256' in o else '');trysave(32,[r,r2])
