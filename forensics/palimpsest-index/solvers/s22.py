import sys;sys.path.insert(0,'/root')
from lib import *
import random
from itertools import combinations
o=load(22,0,'samples.json');R=o['rows'];bd=o['bound'];P=100003;rnd=random.Random(2);res=[];print(len(R))
for i,j in combinations(range(6),2):
    rows=[([1]+r['features']+[r['features'][i]*r['features'][j]],r['output'],r['id']) for r in R]
    for _ in range(1500):
        s=rnd.sample(rows,8);x=gsolve([a+[y] for a,y,_ in s],P)
        if x is None: continue
        x=[v if v<P//2 else v-P for v in x]
        if max(map(abs,x))>bd: continue
        bad=[k for a,y,k in rows if sum(p*q for p,q in zip(a,x))!=y]
        if len(bad)==o['corrupt_rows'] and x[7]:
            res.append(f"{i},{j}|{','.join(map(str,x))}|{','.join(sorted(bad))}");break
print(res)
o=load(22,1);C=o['constraints'];S=sorted({x for a,b,_ in C for x in(a,b)});print({k:v for k,v in o.items() if k!='constraints'},len(C),len(S))
best=(0,)
for _ in range(20000):
    c=C[:];rnd.shuffle(c);comp={s:(s,0) for s in S};mem={s:[s] for s in S}
    for a,b,d in c:
        ra,pa=comp[a];rb,pb=comp[b]
        if ra!=rb:
            sh=pa+d-pb
            for t in mem[rb]: comp[t]=(ra,comp[t][1]+sh)
            mem[ra]+=mem.pop(rb)
    k=sum(comp[b][1]-comp[a][1]==d for a,b,d in C)
    if k>best[0]: best=(k,dict(comp));print(k,len(C))
    if k==len(C)-6: break
q=sorted(S,key=lambda s:best[1][s][1]);A=[','.join(q),','.join(q[::-1])];print(A,[chk(o,x) for x in A] if 'answer_sha256' in o else '')
trysave(22,[res,A])
