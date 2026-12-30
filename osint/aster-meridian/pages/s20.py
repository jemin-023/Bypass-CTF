from lib import *;import random,itertools;from collections import Counter
A=load(20);o=A[0][1]['observations.json'];p=o['p']
xmap={(x*x+17*x+9)%p:x for x in range(1,101)}
pts=[(xmap[a],v) for a,b,v in o['shares']];assert all((x**3+3*x)%p==b for (x,_),(a,b,v) in zip(pts,o['shares']))
def interp(P):
  n=len(P);co=[0]*n
  for i,(xi,yi) in enumerate(P):
    num=[1];den=1
    for j,(xj,_) in enumerate(P):
      if j!=i:num=[(a-xj*b)%p for a,b in zip([0]+num,num+[0])];den=den*(xi-xj)%p
    f=yi*pow(den,-1,p)%p;co=[(c+f*nn)%p for c,nn in zip(co,num)]
  return co
ev=lambda co,x:sum(c*pow(x,k,p) for k,c in enumerate(co))%p
best=(0,)
for _ in range(5000):
  co=interp(random.sample(pts,12));k=sum(ev(co,x)==y for x,y in pts)
  if k>best[0]:best=(k,co)
  if k>=len(pts)-9:break
print(best[0],len(pts));a1=','.join(map(str,best[1]));print(sha(a1)==o['answer_sha256'])
rc=A[1][1]['relative-control.json'];br=A[1][1]['beacon-ranges.json']
SP=[]
for perm in itertools.permutations(range(3)):
  for sg in itertools.product((1,-1),repeat=3):SP.append((perm,sg))
app=lambda T,v:tuple(T[0]*T[1][1][i]*v[T[1][0][i]]+T[2][i] for i in range(3))
T={'F0':(1,((0,1,2),(1,1,1)),(0,0,0))};badties=[]
pending=list(rc['ties'])
from collections import defaultdict
pairs=defaultdict(list)
for t in rc['ties']:pairs[(t['a'],t['b'])].append(t)
while len(T)<5:
  for (a,b),ts in pairs.items():
    if (a in T)==(b in T):continue
    known,unk=(a,b) if a in T else (b,a)
    obs=[(app(T[known],t['a_local' if known==a else 'b_local']),t['b_local' if known==a else 'a_local'],t['id']) for t in ts]
    best=(0,)
    for s in rc['scales']:
      for sp in SP:
        c=Counter(tuple(g[i]-s*sp[1][i]*l[sp[0][i]] for i in range(3)) for g,l,_ in obs)
        off,n=c.most_common(1)[0]
        if n>best[0]:best=(n,(s,sp,off))
    T[unk]=best[1];print(a,b,unk,best)
for (a,b),ts in pairs.items():
  for t in ts:
    if app(T[a],t['a_local'])!=app(T[b],t['b_local']):badties.append(t['id'])
print(len(badties))
St=[(s['id'],app(T[s['frame']],s['local']),s['squared_range']) for s in br['stations']]
from fractions import Fraction as Fr
def tri(S):
  (i0,g0,r0)=S[0];rows=[]
  for _,g,r in S[1:]:
    rows.append([2*(g[k]-g0[k]) for k in range(3)]+[ (sum(x*x for x in g)-r)-(sum(x*x for x in g0)-r0)])
  M=[[Fr(x) for x in r] for r in rows]
  for c in range(3):
    k=next((i for i in range(c,3) if M[i][c]!=0),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];M[c]=[x/M[c][c] for x in M[c]]
    for i in range(3):
      if i!=c:f=M[i][c];M[i]=[a-f*b for a,b in zip(M[i],M[c])]
  B=[M[i][3] for i in range(3)]
  if any(x.denominator!=1 for x in B):return None
  return tuple(int(x) for x in B)
cand=Counter()
for _ in range(4000):
  B=tri(random.sample(St,4))
  if B:cand[B]+=1
res=[]
for B,_ in cand.most_common(10):
  k=[sid for sid,g,r in St if sum((g[i]-B[i])**2 for i in range(3))==r];res.append((len(k),B,k))
res.sort(reverse=True);print([(n,B) for n,B,_ in res[:4]])
lo,hi=br['bounds']
tb=[r for r in res if r[0]==17 and all(lo<=x<=hi for x in r[1])];print(tb[:2])
fb=[r for r in res if r[0]==15];used=set(tb[0][2])|set(fb[0][2])
badr=sorted(sid for sid,_,_ in St if sid not in used);print(badr)
B=tb[0][1];a2='%d,%d,%d|%s|%s'%(*B,','.join(sorted(badties)),','.join(badr));print(a2)
save(20,[a1,a2])
