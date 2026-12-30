import sys;sys.path.insert(0,'/root');sys.setrecursionlimit(100000)
from lib import *
from functools import lru_cache
from collections import Counter,defaultdict
J=load(20,0,'job-shop.json')['jobs'];n=len(J)
@lru_cache(None)
def f(cnt,jr,mr):
    best=None
    for j in range(n):
        if cnt[j]<3:
            m,d=J[j][cnt[j]];t=max(jr[j],mr[m])+d
            v=f(cnt[:j]+(cnt[j]+1,)+cnt[j+1:],jr[:j]+(t,)+jr[j+1:],mr[:m]+(t,)+mr[m+1:])
            v=(max(v[0],t),(j,)+v[1])
            if best is None or v<best: best=v
    return best or (max(mr),())
v=f((0,)*n,(0,)*n,(0,0,0));r=f"{v[0]}|"+','.join(map(str,v[1]));print(r)
o=load(20,1,'compound-traces.json');rec=load(20,1,'recording.json');T=o['traces']
print({k:v for k,v in o.items() if k!='traces'},{k:v for k,v in rec.items() if k!='encoded'},len(T),Counter(len(t['inputs']) for t in T))
S=o['states'];I=o['input_symbols'];out={}
F=defaultdict(Counter)
for t in T: F[t['start'],t['inputs'][0]][t['outputs'][0]]+=1
out={k:c.most_common(1)[0][0] for k,c in F.items()};print(len(out),all(len(c)==1 for c in F.values()))
nx={};V=defaultdict(Counter)
for t in T:
    if len(t['inputs'])==1: V[t['start'],t['inputs']][t['end']]+=5
    else:
        for q in S:
            if out.get((q,t['inputs'][1]))==t['outputs'][1]: V[t['start'],t['inputs'][0]][q]+=1
print({k:c.most_common(3) for k,c in list(V.items())[:8]})
nx={k:c.most_common(1)[0][0] for k,c in V.items()}
def score(nx):
    b=0
    for t in T:
        q=t['start']
        for i,y in zip(t['inputs'],t['outputs']): b+=out[q,i]!=y;q=nx[q,i]
        b+=5*(q!=t['end'])
    return b
cur=score(nx);print('score',cur);imp=True
while imp:
    imp=False
    for k in list(nx):
        for q in S:
            old=nx[k];nx[k]=q;s=score(nx)
            if s<cur: cur=s;imp=True;print(k,old,q,s)
            else: nx[k]=old
print('errs',cur)
import zlib
em=0
for t in T:
    q=t['start']
    for i in t['inputs']: q=nx[q,i]
    em+=q!=t['end']
print('end mismatches',em)
q=rec['initial'];s=''
for y in rec['encoded']:
    i=[i for i in I if out[q,i]==y];assert len(i)==1;s+=i[0];q=nx[q,i[0]]
print(s,q==rec['terminal'],zlib.crc32(s.encode())==rec['crc32'])
tb='\n'.join(f'{a},{i},{out[a,i]},{nx[a,i]}' for a in S for i in I)
trysave(20,[r,s+'|'+hashlib.sha256(tb.encode()).hexdigest()])
