from lib import *
import random
from fractions import Fraction as Fr
from collections import Counter,defaultdict
E={}
for e in note(5)['evidence']: E.update(e['json'])
T=defaultdict(list)
for t in E['ties']: T[t['a'],t['b']].append(t)
rel={};bad=[]
for (a,b),ts in T.items():
    ax=[]
    for i in range(3):
        best=max((Counter(Fr(t['a_local'][i])-r*t['b_local'][j] for t in ts).most_common(1)[0][::-1]+(j,r) for j in range(3) for r in {Fr(s*p,q) for s in(1,-1) for p in(1,2,3) for q in(1,2,3)}),key=lambda z:z[0])
        ax.append(best)
    rel[a,b]=[(j,r,o) for _,o,j,r in ax]
    f=lambda v:[r*v[j]+o for j,r,o in rel[a,b]]
    bb=[t['id'] for t in ts if f(t['b_local'])!=t['a_local']]; bad+=bb
    print(a,b,len(ts),[(n,j,str(r),str(o)) for n,o,j,r in ax],bb)
M={'F0':[(0,Fr(1),Fr(0)),(1,Fr(1),Fr(0)),(2,Fr(1),Fr(0))]}
def comp(A,B): return [(B[j][0],r*B[j][1],r*B[j][2]+o) for j,r,o in A]
def inv(A):
    R=[None]*3
    for i,(j,r,o) in enumerate(A): R[j]=(i,1/r,-o/r)
    return R
for _ in range(6):
    for (a,b),A in rel.items():
        if a in M and b not in M: M[b]=comp(M[a],A)
        elif b in M and a not in M: M[a]=comp(M[b],inv(A))
for (a,b),A in rel.items(): print(a,b,'consistent',comp(M[a],A)==M[b])
print({k:[(j,str(r),str(o)) for j,r,o in v] for k,v in M.items()})
S=[(s['id'],[int(r*s['local'][j]+o) for j,r,o in M[s['frame']]],s['squared_range']) for s in E['stations']]
random.seed(1);C={}
def det(m): return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
for _ in range(20000):
    q=random.sample(S,4);_,p0,d0=q[0];A=[];B=[]
    for _,p,d in q[1:]:
        A.append([2*(p[i]-p0[i]) for i in range(3)]);B.append(d0-d+sum(x*x for x in p)-sum(x*x for x in p0))
    D=det(A)
    if not D: continue
    x=[]
    for i in range(3):
        n=det([[B[r] if c==i else A[r][c] for c in range(3)] for r in range(3)])
        if n%D: break
        x.append(n//D)
    if len(x)<3 or tuple(x) in C: continue
    C[tuple(x)]=[i for i,p,d in S if sum((u-v)**2 for u,v in zip(x,p))==d]
top=sorted(C.items(),key=lambda z:-len(z[1]))[:3]; print([(k,len(v)) for k,v in top])
x,g=top[0]; h=top[1][1]; ids=[s[0] for s in S]
for br in ([i for i in ids if i not in g],[i for i in ids if i not in g and i not in h]):
    if ans(5,','.join(map(str,x))+'|'+','.join(sorted(bad))+'|'+','.join(sorted(br))): break
