exec(open('lib.py').read())
import random
from fractions import Fraction
J=load(9);O=J[0][0]['json'];R=J[1][0]['json'];random.seed(1)
by=collections.defaultdict(list)
for c,t,l in O['tie_points']:by[c].append((t,l))
model={}
for ch,pts in by.items():
    best=None
    for tri in itertools.combinations(pts,3):
        (x1,y1),(x2,y2),(x3,y3)=tri
        if len({x1,x2,x3})<3:continue
        d1=Fraction(y2-y1,x2-x1);d2=Fraction(y3-y2,x3-x2);a=(d2-d1)/(x3-x1);b=d1-a*(x1+x2);c=y1-a*x1*x1-b*x1
        if a<=0 or any(v.denominator!=1 for v in(a,b,c)):continue
        a,b,c=int(a),int(b),int(c)
        k=sum(a*t*t+b*t+c==l for t,l in pts)
        if best is None or k>best[0]:best=(k,(a,b,c))
        if k>len(pts)/2+1:break
    model[ch]=best[1];print(ch,best,len(pts))
out=[]
for ch,l in O['targets']:
    a,b,c=model[ch];s=[t for t in range(100000) if a*t*t+b*t+c==l];assert len(s)==1,(ch,s);out.append(s[0])
a1=','.join(map(str,out))
assert hashlib.sha256(a1.encode()).hexdigest()==O['answer_sha256'];print('clocks verified')
n=R['nodes'];G=[[] for _ in range(n)]
for pid,u,v,cap,cost in R['edges']:
    f=[v,cap,cost,None,pid];r=[u,0,-cost,f,None];f[3]=r;G[u].append(f);G[v].append(r)
need=R['demand'];tot=0
while need:
    dist=[1<<60]*n;dist[0]=0;par=[None]*n
    for _ in range(n):
        for u in range(n):
            for e in G[u]:
                if e[1] and dist[u]+e[2]<dist[e[0]]:dist[e[0]]=dist[u]+e[2];par[e[0]]=e
    path=[];v=n-1
    while v:e=par[v];path.append(e);v=e[3][0]
    q=min(need,min(e[1] for e in path))
    for e in path:e[1]-=q;e[3][1]+=q;tot+=q*e[2]
    need-=q
flows=sorted((e[4],e[3][1]) for u in range(n) for e in G[u] if e[4] and e[3][1])
a2=f"{tot}|{','.join(f'{i}:{q}' for i,q in flows)}"
finish(9,[a1,a2])
