import json,hashlib,itertools
from fractions import Fraction as F
from collections import defaultdict
D=json.load(open('note11.txt'))['evidence'][0]['json']; G=defaultdict(list)
for c,x,y in D['tie_points']: G[c].append((x,y))
Q={}
for c,P in G.items():
    best=(0,)
    for (x,y),(s,t),(p,q) in itertools.combinations(P,3):
        if len({x,s,p})<3: continue
        d1=F(t-y,s-x); a=(F(q-y,p-x)-d1)/(p-s); b=d1-a*(x+s); k=y-a*x*x-b*x
        if a<=0 or any(z.denominator>1 for z in(a,b,k)): continue
        n=sum(a*u*u+b*u+k==v for u,v in P)
        if n>best[0]: best=(n,int(a),int(b),int(k))
    Q[c]=best; print(c,len(P),best)
out=[]
for c,v in D['targets']:
    _,a,b,k=Q[c]; s=[x for x in range(100000) if a*x*x+b*x+k==v]; print(c,s); out.append(s[0] if len(s)==1 else None)
A=','.join(map(str,out)); print(A,hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']); open('a11.txt','w').write(A)
