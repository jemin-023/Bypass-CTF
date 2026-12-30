from lib import *;import itertools
from ortools.sat.python import cp_model
A=load(27);iv=A[0][1]['inventory.json'];it=iv['items']
cls=[[i for i in it if i['class']==c] for c in range(5)]
opts=[[(sum(i['mass'] for i in cb),sum(i['flux'] for i in cb),[i['id'] for i in cb]) for cb in itertools.combinations(cls[c],k)] for c,k in enumerate(iv['class_counts'])]
print([len(o) for o in opts])
def comb(groups):
  res=[(0,0,[])]
  for g in groups:res=[(a+m,b+f,ids+i) for a,b,ids in res for m,f,i in g]
  return res
L=comb(opts[:2]+opts[4:]);R={}
for a,b,ids in comb(opts[2:4]):R.setdefault((a,b),[]).append(ids)
sols=[sorted(ids+r) for a,b,ids in L for r in R.get((iv['total_mass']-a,iv['total_flux']-b),[])]
print(len(sols));a1=','.join(sols[0])
cg=A[1][1]['cages.json'];N=cg['size']
m=cp_model.CpModel();g=[m.NewIntVar(1,N,'g%d'%i) for i in range(N*N)]
for r in range(N):m.AddAllDifferent(g[r*N:(r+1)*N]);m.AddAllDifferent([g[c*N+r] for c in range(N)])
for c in cg['cages']:m.Add(sum(g[i] for i in c['cells'])==c['sum'])
for i,v in cg['givens']:m.Add(g[i]==v)
s=cp_model.CpSolver();s.parameters.max_time_in_seconds=60;s.Solve(m);a2=''.join(str(s.Value(v)) for v in g)
m.AddBoolOr([m.NewBoolVar('z')]) if False else None
bs=[]
for i in range(N*N):
  b=m.NewBoolVar('b%d'%i);m.Add(g[i]!=int(a2[i])).OnlyEnforceIf(b);bs.append(b)
m.AddBoolOr(bs);s2=cp_model.CpSolver();s2.parameters.max_time_in_seconds=60;print('alt',s2.StatusName(s2.Solve(m)))
print(a2);save(27,[a1,a2])
