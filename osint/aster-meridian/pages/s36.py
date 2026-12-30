from lib import *;import zlib
A=load(36);c=A[0][1]['compound-lexicon.json'];L=A[0][1]['long-inscription.json'];ex=c['examples'];syms=c['symbols']
dom={s:None for s in syms}
for e in ex:
  g,t=e['gloss'],e['encoded']
  dom[g[0]]=(dom[g[0]] or set(t[:k] for k in range(2,5)))&set(t[:k] for k in range(2,5)) if dom[g[0]] is not None else set(t[:k] for k in range(2,5))
for s in syms:
  if dom[s] is None:dom[s]=set()
# symbols never first: collect from any position
allc=set(e['encoded'][i:i+k] for e in ex for i in range(len(e['encoded'])) for k in range(2,5))
for s in syms:
  if not dom[s]:dom[s]=set(allc)
changed=True
while changed:
  changed=False
  for e in ex:
    g,t=e['gloss'],e['encoded'];ok={0:set(),1:set(),2:set()}
    for a in dom[g[0]]:
      if not t.startswith(a):continue
      r=t[len(a):]
      for b in dom[g[1]]:
        if not r.startswith(b):continue
        r2=r[len(b):]
        if r2 in dom[g[2]] and (g[0]!=g[1] or a==b) and (g[0]!=g[2] or a==r2) and (g[1]!=g[2] or b==r2):ok[0].add(a);ok[1].add(b);ok[2].add(r2)
    for i in range(3):
      new=dom[g[i]]&ok[i]
      # same symbol may appear twice: intersect handled
      if new!=dom[g[i]]:dom[g[i]]=new;changed=True
print({s:len(v) for s,v in dom.items()})
code={s:next(iter(v)) for s,v in dom.items()};inv={v:k for k,v in code.items()}
t=L['encoded'];out='';i=0
while i<len(t):
  for k in range(2,5):
    if t[i:i+k] in inv:out+=inv[t[i:i+k]];i+=k;break
  else:raise Exception('stuck')
print(out,len(out)==L['symbol_count'],zlib.crc32(out.encode())==L['crc32'])
a1=out+'|'+','.join(code[s] for s in syms)
P=A[1][1]['polygon.json'];n=P['vertices'];W=P['diagonal_cost']
from functools import lru_cache
import sys;sys.setrecursionlimit(10000)
@lru_cache(None)
def f(i,j):
  if j-i<2:return (0,())
  best=None
  for k in range(i+1,j):
    a,b=f(i,k),f(k,j);cost=a[0]+b[0];ds=set(a[1])|set(b[1])
    if k-i>1:cost+=W[i][k];ds.add((i,k))
    if j-k>1:cost+=W[k][j];ds.add((k,j))
    cand=(cost,tuple(sorted(ds)))
    if best is None or cand<best:best=cand
  return best
r=f(0,n-1);print(len(r[1]),n-3)
a2='%d|%s'%(r[0],','.join('%d-%d'%d for d in r[1]));save(36,[a1,a2])
