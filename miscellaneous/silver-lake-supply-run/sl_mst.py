#Marked bridge repair
import itertools
def solve(d):
  E=d['edges'];n=1+max(max(e[0],e[1]) for e in E);best=None
  for comb in itertools.combinations(range(len(E)),n-1):
    if sum(E[i][3] for i in comb)!=d['red_required']:continue
    p=list(range(n))
    def f(x):
      while p[x]!=x:p[x]=p[p[x]];x=p[x]
      return x
    ok=True
    for i in comb:
      a,b=f(E[i][0]),f(E[i][1])
      if a==b:ok=False;break
      p[a]=b
    if not ok:continue
    c=sum(E[i][2] for i in comb)
    if best is None or c<best[0]:best=(c,list(comb))
  return [best[0],best[1]]
