from lib import *
from itertools import permutations,product
c0,c1,c2=census
P=list(permutations(range(1,6)))
def lat():
    out=[]
    def rec(g):
        r=len(g)
        if r==5: out.append(g); return
        for p in P:
            t=g+[p]
            if any(p[c] in [q[c] for q in g] for c in range(5)): continue
            if all(t[a][b]+t[d][e]==s for a,b,d,e,s in c0['sums'] if d<=r and r in(a,d)): rec(t)
    rec([]); return out
A=[[list(r) for r in g] for g in lat()]
B=[list(p) for p in permutations(range(8)) if all(p.index(b)-p.index(a)==d for a,b,d in c1['offsets'])]
C=[list(v) for v in product((0,1),repeat=13) if all(sum(v[i] for i in g)==s for g,s in c2['counts'])]
print(A,B,C)
for a in A:
  for b in B:
    for c in C: ans(0,hashlib.sha256(json.dumps([a,b,c],separators=(',',':')).encode()).hexdigest())
