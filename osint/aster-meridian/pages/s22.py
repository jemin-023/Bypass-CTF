from lib import *
from ortools.sat.python import cp_model
A=load(22);P=A[0][1]['projection.json'];W,H=P['width'],P['height'];Ms=P['measurements'];print(len(Ms),[k for k in P])
def solve(extra=None):
  m=cp_model.CpModel();x=[m.NewIntVar(0,P['max_cell'],'x%d'%i) for i in range(W*H)]
  for r in range(H):m.Add(sum(x[r*W+c] for c in range(W))==P['row_totals'][r])
  for c in range(W):m.Add(sum(x[r*W+c] for r in range(H))==P['column_totals'][c])
  ok=[m.NewBoolVar('o%d'%i) for i in range(len(Ms))]
  for o,mm in zip(ok,Ms):m.Add(sum(a*v for a,v in zip(mm['mask'],x))==mm['reading']).OnlyEnforceIf(o)
  m.Add(sum(ok)>=len(Ms)-7)
  if extra:extra(m,x)
  s=cp_model.CpSolver();s.parameters.max_time_in_seconds=60;st=s.Solve(m)
  if st not in(cp_model.OPTIMAL,cp_model.FEASIBLE):return None
  return [s.Value(v) for v in x],[Ms[i]['id'] for i,o in enumerate(ok) if not s.Value(o)]
g,bad=solve();print(g,bad)
g2=solve(lambda m,x:m.AddBoolOr([m.NewBoolVar('d%d'%i) for i in range(0)]+[ (lambda b:(m.Add(x[i]!=g[i]).OnlyEnforceIf(b),b)[1])(m.NewBoolVar('n%d'%i)) for i in range(W*H)]))
print('second',g2)
a1=''.join(map(str,g))+'|'+','.join(sorted(bad))
p=A[1][1]['parse.json'];T=p['terminals'];n=len(T);sy=p['symbols']
best={}
for i,t in enumerate(T):
  for X in sy:best[(i,i+1,X)]=(p['leaf_costs'][X][t],'%s(%d)'%(X,t))
for L in range(2,n+1):
  for i in range(n-L+1):
    j=i+L
    for X,Lf,R,c in p['rules']:
      for k in range(i+1,j):
        a=best.get((i,k,Lf));b=best.get((k,j,R))
        if a and b:
          cand=(c+a[0]+b[0],'%s(%s,%s)'%(X,a[1],b[1]))
          if (i,j,X) not in best or cand<best[(i,j,X)]:best[(i,j,X)]=cand
r=best[(0,n,p['root'])];a2='%d|%s'%r;print(a2)
save(22,[a1,a2])
