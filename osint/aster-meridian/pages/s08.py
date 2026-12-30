from lib import *;import itertools,random
A=load(8);J=A[0][1]['job-shop.json']['jobs'];nm=A[0][1]['job-shop.json']['machines']
best=[10**9,None]
def lb(nxt,jr,mr):
  b=max(max(jr),max(mr))
  for j in range(5):b=max(b,jr[j]+sum(d for _,d in J[j][nxt[j]:]))
  for m in range(nm):b=max(b,mr[m]+sum(d for j in range(5) for mm,d in J[j][nxt[j]:] if mm==m))
  return b
def dfs(seq,nxt,jr,mr,strict):
  b=lb(nxt,jr,mr)
  if b>best[0] or (strict and b>=best[0]):return
  if len(seq)==15:
    if b<best[0]:best[0]=b;best[1]=seq[:]
    return
  for j in range(5):
    if nxt[j]<3:
      m,d=J[j][nxt[j]];t=max(jr[j],mr[m])+d
      jr2=jr[:];mr2=mr[:];jr2[j]=t;mr2[m]=t;nxt2=nxt[:];nxt2[j]+=1
      seq.append(j);dfs(seq,nxt2,jr2,mr2,strict);seq.pop()
      if not strict and best[1] is not None and len(seq)==0:pass
dfs([],[0]*5,[0]*5,[0]*nm,True);opt=best[0];print(opt,best[1])
# lex smallest with makespan==opt
found=[]
def dfs2(seq,nxt,jr,mr):
  if found:return
  if lb(nxt,jr,mr)>opt:return
  if len(seq)==15:found.append(seq[:]);return
  for j in range(5):
    if nxt[j]<3:
      m,d=J[j][nxt[j]];t=max(jr[j],mr[m])+d
      jr2=jr[:];mr2=mr[:];jr2[j]=t;mr2[m]=t;nxt2=nxt[:];nxt2[j]+=1
      seq.append(j);dfs2(seq,nxt2,jr2,mr2);seq.pop()
dfs2([],[0]*5,[0]*5,[0]*nm);a1='%d|%s'%(opt,','.join(map(str,found[0])));print(a1)
o=A[1][1]['observations.json'];print([k for k in o])
res=[]
def solve(rows,p):
  M=[r[:] for r in rows];n=5;r=0
  for c in range(n):
    piv=next((i for i in range(r,len(M)) if M[i][c]%p),None)
    if piv is None:return None
    M[r],M[piv]=M[piv],M[r];iv=pow(M[r][c],-1,p);M[r]=[x*iv%p for x in M[r]]
    for i in range(len(M)):
      if i!=r and M[i][c]:f=M[i][c];M[i]=[(a-f*b)%p for a,b in zip(M[i],M[r])]
    r+=1
  return [M[i][5] for i in range(5)]
sols=[]
for t in o['tables']:
  p=t['p'];R=t['rows'];bestc=(0,)
  for _ in range(3000):
    x=solve(random.sample(R,5),p)
    if x is None:continue
    n=sum(sum(a*b for a,b in zip(r[:5],x))%p==r[5]%p for r in R)
    if n>bestc[0]:bestc=(n,x)
  print(p,len(R),bestc);sols.append((p,bestc[1]))
from math import prod
P=prod(p for p,_ in sols);xs=[]
for i in range(5):
  v=0
  for p,x in sols:q=P//p;v+=x[i]*q*pow(q,-1,p)
  xs.append(v%P)
a2=','.join(map(str,xs));print(a2,sha(a2)==o.get('answer_sha256'))
save(8,[a1,a2])
