import sys;sys.path.insert(0,'/root')
from lib import *
import itertools
o=load(9,0,'network.json');print({k:v for k,v in o.items() if k not in('nodes','edges')},len(o['edges']))
L=load(9,1,'left-register.json');R=load(9,1,'right-register.json');print({k:v for k,v in L.items() if k!='records'},{k:v for k,v in R.items() if k!='records'},len(L['records']),len(R['records']))
from collections import Counter,defaultdict
cal=R['calibration'];tr=[]
for j in range(5):
    best=max((Counter(r[j]-s*l[p] for l,r in cal).most_common(1)[0][::-1],p,s) for p in range(5) for s in(1,-1));tr.append((best[1],best[2],best[0][1]))
    print(j,best)
prs=[]
for a in L['records']:
    v=[s*a['signature'][p]+f for p,s,f in tr]
    c=[b['id'] for b in R['records'] if sum(x==y for x,y in zip(v,b['signature']))>=4];assert len(c)==1,c
    prs.append(f"{a['id']}:{c[0]}")
assert len({p.split(':')[1] for p in prs})==23
r2=','.join(sorted(prs));print(r2)
adj=defaultdict(list);cols=sorted({e[7] for e in o['edges']});full=sum(1<<cols.index(c) for c in cols);print(cols)
for e in o['edges']: adj[e[1]].append(e)
c1,c2=o['checkpoints'];end=o['nodes'][-1]
# backward lower bounds for resources
INF=10**9
def lb(k):
    d={n:INF for n in o['nodes']};d[end]=0
    for _ in o['nodes']:
        for e in o['edges']:
            if d[e[2]]+e[k]<d[e[1]]: d[e[1]]=d[e[2]]+e[k]
    return d
lt,le,lr=lb(4),lb(5),lb(6)
import heapq
fr=defaultdict(list);h=[(0,0,(o['nodes'][0],),'',0,0,None,0,0,0)] # cost,time,seq,vid,en,ri,col,mask,stage,v(0 none,1 has,2 used)
best=None;n=0
while h:
    c,t,sq,vid,en,ri,col,mask,st,v=heapq.heappop(h)
    if best and c>best[0]: break
    u=sq[-1];key=(u,col,mask,st,v);n+=1
    if any(C<=c and T<=t and E_<=en and R_<=ri and (C<c or (S,V)<=(sq,vid)) for C,T,E_,R_,S,V in fr[key]): continue
    fr[key].append((c,t,en,ri,sq,vid))
    if u==end and st==2 and v==2 and mask==full:
        if best is None or (c,t,sq,vid)<best: best=(c,t,sq,vid)
    for i,a,b,toll,du,eg,rk,cl,per,ph,sp in adj[u]:
        d=t
        while (d-ph)%per>=sp: d+=1
        T=d+du;E1=en+eg;R1=ri+rk
        if T+lt[b]>o['deadline'] or E1+le[b]>o['energy'] or R1+lr[b]>o['risk']: continue
        base=c+(o['change_fee'] if col is not None and cl!=col else 0);m=mask|1<<cols.index(cl)
        s2=st;v2=v
        if b==c1 and st==0: s2=1;
        elif b==c2 and st==1: s2=2
        g=1 if (b==c1 and st==0) else 0
        heapq.heappush(h,(base+toll,T,sq+(b,),vid,E1,R1,cl,m,s2,1 if g else v))
        if v==1 and cl==o['permit_color']: heapq.heappush(h,(base+max(0,toll-o['permit_discount']),T,sq+(b,),i,E1,R1,cl,m,s2,2))
print(n,best)
r=[f"{'>'.join(best[2])}|{best[3]}|{best[0]}|{best[1]}"]
trysave(9,[r,r2])
