import sys;sys.path.insert(0,'/root')
from lib import *
import random
from itertools import combinations
o=load(27,0,'logic-samples.json');ex=o['examples'];print({k:str(v)[:150] for k,v in o.items() if k!='examples'},len(ex))
mon=[()]+[(i,) for i in range(8)]+list(combinations(range(8),2));mv=lambda x:sum(1<<t for t,m in enumerate(mon) if all(x>>i&1 for i in m))
V=[mv(x) for x in range(256)];rnd=random.Random(3);T=[0]*256
def lin(rows,n):
    piv={}
    for v,b in rows:
        for c,(pv,pb) in piv.items():
            if v>>c&1: v^=pv;b^=pb
        if not v: 
            continue
        c=v.bit_length()-1
        for k in piv:
            if piv[k][0]>>c&1: piv[k]=(piv[k][0]^v,piv[k][1]^b)
        piv[c]=(v,b)
        if len(piv)==n: return sum(pb<<c for c,(pv,pb) in piv.items())
for j in range(8):
    best=(0,0)
    for _ in range(150):
        s=ex[:];rnd.shuffle(s);x=lin([(V[a],y>>j&1) for a,y in s],37)
        k=sum((bin(x&V[a]).count('1')&1)==(y>>j&1) for a,y in ex);best=max(best,(k,x))
    print(j,best[0],end=' ')
    for a in range(256): T[a]|=(bin(best[1]&V[a]).count('1')&1)<<j
print(len(set(T)));inv={v:k for k,v in enumerate(T)}
ck=[k for k in o if k!='examples' and isinstance(o[k],(list,str))][0];ct=o[ck];ct=list(bytes.fromhex(ct)) if isinstance(ct,str) else ct
msg=bytes(inv[c] for c in ct);print(msg);r=msg.decode()+'|'+bytes(T).hex()
o=load(27,1);X=[0]*5;Mx=1;print({k:v for k,v in o.items() if k!='tables'})
for t in o['tables']:
    p=t['p'];R=t['rows'];f=set()
    for s in combinations(R,5):
        x=gsolve(s,p)
        if x and sum((sum(a*b for a,b in zip(q,x))-q[5])%p==0 for q in R)>=len(R)-3: f.add(tuple(x))
        if len(f)>1: break
    assert len(f)==1,(p,f);x=f.pop()
    X=[a+Mx*((b-a)*pow(Mx,-1,p)%p) for a,b in zip(X,x)];Mx*=p
r2=','.join(map(str,X));print(r2);trysave(27,[r,r2])
