exec(open('lib.py').read())
import heapq
J=load(15);R=J[0][0]['json'];Gt=J[1][0]['json'];N=J[1][1]['json']
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def on(p,o,d):
    v=tuple(x-y for x,y in zip(p,o));return cross(v,d)==(0,0,0) and sum(x*y for x,y in zip(v,d))>=0
from fractions import Fraction as Fr
pts={}
for (i,o1,d1),(j,o2,d2) in itertools.combinations(R['rays'],2):
    c=cross(d1,d2);cc=sum(x*x for x in c)
    if not cc:continue
    w=tuple(b-a for a,b in zip(o1,o2));t=Fr(sum(x*y for x,y in zip(cross(w,d2),c)),cc)
    p=tuple(o+t*d for o,d in zip(o1,d1))
    if p not in pts and on(p,o1,d1) and on(p,o2,d2):
        pts[p]=sum(on(p,o,d) for _,o,d in R['rays'])
top=sorted(pts.items(),key=lambda kv:-kv[1])[:3];print(top)
tp=[p for p,k in pts.items() if k==18];assert len(tp)==1
a1=f"{','.join(str(x) for x in tp[0])}|{','.join(sorted(i for i,o,d in R['rays'] if not on(tp[0],o,d)))}"
lo,hi=Gt['period_range'];sched={}
for g in Gt['gates']:
    s=[(p,a,sp) for p in range(lo,hi+1) for a in range(p) for sp in range(1,p) if sum(((t-a)%p<sp)!=bool(v) for t,v in g['observations'])==g['faults']]
    assert len(s)==1,(g['gate'],s);sched[g['gate']]=s[0]
sa=';'.join(f"{k}:{','.join(map(str,sched[k]))}" for k in sorted(sched))
adj=collections.defaultdict(list)
for e in N['edges']:adj[e[1]].append(e)
full=frozenset(range(4));cp=N['checkpoints'];start,goal=N['nodes'][0],N['nodes'][-1]
cps=lambda n,k:k+1 if k<2 and n==cp[k] else k
h=[(0,0,(start,),'',0,0,cps(start,0),frozenset(),-1)];seen=collections.defaultdict(list);r=None
while h:
    cost,t,path,vid,en,rk,k,cs,last=heapq.heappop(h);n=path[-1]
    if n==goal and k==2 and vid and cs==full:r=f"{'>'.join(path)}|{vid}|{cost}|{t}";break
    key=(n,k,vid!='',cs,last);L=seen[key]
    if any(c<=cost and tt<=t and e<=en and x<=rk and (c<cost or (p,v)<=(path,vid)) for c,tt,e,x,p,v in L):continue
    L.append((cost,t,en,rk,path,vid))
    for eid,u,v,toll,dur,eg,risk,col,gate in adj[n]:
        p,a,sp=sched[gate];T=t
        while (T-a)%p>=sp:T+=1
        T2=T+dur;e2=en+eg;r2=rk+risk
        if T2>N['deadline'] or e2>N['energy'] or r2>N['risk']:continue
        fee=N['change_fee'] if last!=-1 and col!=last else 0
        opts=[(toll,vid)]
        if k>=1 and not vid and col==N['permit_color']:opts.append((max(0,toll-N['permit_discount']),eid))
        for tl,vv in opts:heapq.heappush(h,(cost+tl+fee,T2,path+(v,),vv,e2,r2,cps(v,k),cs|{col},col))
assert r;a2=sa+'|'+r
finish(15,[a1,a2])
