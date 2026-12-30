import json,sys
from functools import lru_cache
d=json.loads(open('/tmp/sl/out/inner.txt').readline());L=d['layers'];Gl=d['glyphs'];B=d['budget'];n=len(L)
sys.setrecursionlimit(10000);NEG=-10**9
@lru_cache(None)
def g(i,u,b):
  if i==n:return 0
  r=NEG
  for p,v,c,w in L[i]:
    if p==u and c<=b:
      x=g(i+1,v,b-c)
      if x>NEG:r=max(r,x+w)
  return r
u,b=0,B;seq=[0];tot=g(0,0,B)
for i in range(n):
  opts=sorted((v,c,w) for p,v,c,w in L[i] if p==u and c<=b and g(i+1,v,b-c)+w==g(i,u,b))
  v,c,w=opts[0];seq.append(v);u=v;b-=c
print(tot,B-b);print(''.join(Gl[i][seq[i+1]] for i in range(n)))
