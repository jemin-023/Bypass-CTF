import sys;sys.path.insert(0,'/root')
from lib import *
o=load(37,0,'foundry.json');W,H=o['width'],o['height'];ho={tuple(h) for h in o['holes']};print({k:v for k,v in o.items() if k not in('holes','pieces')})
an=[v for k,v in o.items() if 'anchor' in k][0]
an=dict(an) if isinstance(an,dict) else {a['id'] if 'id' in a else a['piece']:next(v for v in a.values() if isinstance(v,list)) for a in an} if isinstance(an[0],dict) else an
PL={}
for i,c in o['pieces'].items():
    S=set()
    for sw in(0,1):
        for a in(1,-1):
            for b in(1,-1):
                q=[((y,x) if sw else (x,y)) for x,y in c];q=[(a*x,b*y) for x,y in q]
                for dx in range(-W,2*W):
                    for dy in range(-H,2*H):
                        f=frozenset((x+dx,y+dy) for x,y in q)
                        if all(0<=x<W and 0<=y<H and (x,y) not in ho for x,y in f): S.add(f)
    if isinstance(an,dict):
        if i in an: S={f for f in S if tuple(an[i]) in f}
    PL[i]=S
print(an,sum(len(c) for c in o['pieces'].values()),W*H-len(ho));cells={(x,y) for x in range(W) for y in range(H)}-ho;sols=[]
def go(PL,free,acc):
    if len(sols)>3: return
    if not PL:
        if not free: sols.append(acc)
        return
    b=min(PL,key=lambda i:len(PL[i]));n=len(PL[b]);opts=[(b,f) for f in PL[b]]
    cc={}
    for i,S in PL.items():
        for f in S:
            for x in f: cc.setdefault(x,[]).append((i,f))
    for x in free:
        if len(cc.get(x,[]))<len(opts): opts=cc.get(x,[])
    for i,f in opts:
        go({j:{g for g in S if not g&f} for j,S in PL.items() if j!=i},free-f,{**acc,i:f})
go(PL,frozenset(cells),{});print(len(sols))
A=['|'.join(i+':'+','.join(f'{x}.{y}' for x,y in sorted(s[i],key=k)) for i in sorted(s)) for s in sols for k in(lambda c:(c[1],c[0]),lambda c:c)]
g=load(37,1,'gate-experiments.json');n=load(37,1,'network.json');print({k:v for k,v in n.items() if k not in('nodes','edges')});SC={};lo,hi=g['period_range']
for G in g['gates']:
    c=[(p,a,s) for p in range(lo,hi+1) for a in range(p) for s in range(1,p) if sum(((t-a)%p<s)!=bool(y) for t,y in G['observations'])==G['faults']];print(G['gate'],c);assert len(c)==1;SC[G['gate']]=c[0]
b=route(n,lambda e,t:(t-SC[e][1])%SC[e][0]<SC[e][2],n['edges']);print(b)
r=';'.join(f"{k}:{','.join(map(str,SC[k]))}" for k in sorted(SC))+f"|{'>'.join(b[2])}|{b[3]}|{b[0]}|{b[1]}";print(r);trysave(37,[A,r])
