from lib import *;from collections import Counter;import random,zlib
A=load(17);cal=A[0][1]['calibration.json'];cap=A[0][1]['capture.json'];p=cal['modulus']
perm=[]
for s in range(6):
  c=Counter(l['canonical'].index(l['exported'][s]) for l in cal['channel_labels'] if l['exported'][s] in l['canonical'])
  perm.append(c.most_common(1)[0][0])
print(perm)
unp=lambda e:[e[perm.index(j)] for j in range(6)]
S=cal['samples'];X=[s['stimulus'] for s in S];Y=[unp(s['exported']) for s in S]
def solve(M):  # M rows of 8 (7 coef + rhs) -> 7 sol
  M=[r[:] for r in M]
  for c in range(7):
    k=next((i for i in range(c,7) if M[i][c]%p),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
    for i in range(7):
      if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
  return [M[i][7] for i in range(7)]
Arows=[];bad=set()
for j in range(6):
  best=(0,)
  for _ in range(3000):
    idx=random.sample(range(len(S)),7)
    sol=solve([X[i]+[1,Y[i][j]] for i in idx])
    if sol is None:continue
    ok=[i for i in range(len(S)) if (sum(a*b for a,b in zip(sol,X[i]+[1]))-Y[i][j])%p==0]
    if len(ok)>best[0]:best=(len(ok),sol,ok)
  Arows.append(best[1]);bad|=set(range(len(S)))-set(best[2]);print(j,best[0],len(S))
badids=sorted(S[i]['id'] for i in bad);print(badids)
Am=[r[:6] for r in Arows];b=[r[6] for r in Arows]
# invert Am mod p
M=[Am[i][:]+[int(i==k) for k in range(6)] for i in range(6)]
for c in range(6):
  k=next(i for i in range(c,6) if M[i][c]%p);M[c],M[k]=M[k],M[c];iv=pow(M[c][c],-1,p);M[c]=[x*iv%p for x in M[c]]
  for i in range(6):
    if i!=c and M[i][c]:f=M[i][c];M[i]=[(a-f*bb)%p for a,bb in zip(M[i],M[c])]
Ai=[r[6:] for r in M];prev=cap['initial_feedback'];pt=[]
for blk in cap['blocks']:
  y=unp(blk);z=[(y[i]-b[i])%p for i in range(6)];u=[sum(Ai[i][k]*z[k] for k in range(6))%p for i in range(6)]
  pt+=[(u[i]-prev[i])%p for i in range(6)];prev=y
msg=''.join(cap['alphabet'][v] for v in pt);print(msg,zlib.crc32(msg.encode())==cap['crc32'])
a1=msg+'|'+','.join(badids)
cg=A[1][1]['cargo.json'];w=cg['weights'];C=cg['capacity'];n=len(w);inc={tuple(sorted(x)) for x in cg['incompatibilities']}
def subsets(rem):
  rem=sorted(rem);first=rem[0];rest=rem[1:]
  def gen(cur,load,start):
    yield cur
    for k in range(start,len(rest)):
      i=rest[k]
      if load+w[i]<=C and all((min(i,j),max(i,j)) not in inc for j in cur):
        yield from gen(cur+[i],load+w[i],k+1)
  yield from gen([first],w[first],0)
def feas(rem,k):
  if not rem:return []
  if k==0 or sum(w[i] for i in rem)>k*C:return None
  for s in subsets(rem):
    r=feas(rem-set(s),k-1)
    if r is not None:return [s]+r
  return None
for k in range(1,n+1):
  r=feas(set(range(n)),k)
  if r is not None:break
a2='%d|%s'%(k,';'.join(','.join(map(str,c)) for c in r));print(a2)
save(17,[a1,a2])
