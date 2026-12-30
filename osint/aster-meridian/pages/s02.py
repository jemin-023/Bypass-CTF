from lib import *;import numpy as np
A=load(2)
t,fs=A[0];card=fs['mural-card.json'];th=card['threshold'];N=card['size']
T={n[6:-4]:ppm(b) for n,b in fs.items() if n.endswith('.ppm')}
def edges(im):return [im[0,1:-1],im[1:-1,-1],im[-1,1:-1][::-1],im[1:-1,0][::-1]]  # clockwise
O={(i,k):edges(np.rot90(im,-k)) for i,im in T.items() for k in range(4)}
dark=lambda e:(e<=6).all()
def d(e1,e2):return abs(e1-e2[::-1]).sum()
grid=[None]*(N*N);used=set();sols=[]
def ok(p,i,k):
  r,c=divmod(p,N);e=O[i,k]
  for s,b in ((0,r==0),(1,c==N-1),(2,r==N-1),(3,c==0)):
    if dark(e[s])!=b:return False
  if c and d(O[grid[p-1]][1],e[3])>th:return False
  if r and d(O[grid[p-N]][2],e[0])>th:return False
  return True
def bt(p):
  if p==N*N:sols.append(grid[:]);return
  cand=[card['anchor']] if p==0 else T
  for i in cand:
    if i in used:continue
    for k in range(4):
      if ok(p,i,k):
        grid[p]=(i,k);used.add(i);bt(p+1);used.discard(i);grid[p]=None
bt(0);print(len(sols))
a1=','.join('%s:%d'%x for x in sols[0]);print(a1[:100])
t,fs=A[1];F=fs['foundry.json'];W,H=F['width'],F['height']
holes={tuple(h) for h in F['holes']}
cells=[(x,y) for y in range(H) for x in range(W) if (x,y) not in holes]
def orients(sh):
  res=set()
  for f in(0,1):
    s=[(-x,y) if f else (x,y) for x,y in sh]
    for _ in range(4):
      s=[(y,-x) for x,y in s];mx=min(x for x,_ in s);my=min(y for _,y in s)
      res.add(tuple(sorted((x-mx,y-my) for x,y in s)))
  return res
pl={}
for pid,sh in F['pieces'].items():
  ax=tuple(F['anchors'][pid]);pl[pid]=[]
  for o in orients(sh):
    for dx in range(W):
      for dy in range(H):
        c=[(x+dx,y+dy) for x,y in o]
        if all(q in cells for q in c) and ax in c:pl[pid].append(frozenset(c))
print({k:len(v) for k,v in pl.items()})
sol2=[];asg={}
def bt2(cov):
  if len(sol2)>1:return
  rem=[p for p in pl if p not in asg]
  if not rem:
    if len(cov)==len(cells):sol2.append(dict(asg))
    return
  p=min(rem,key=lambda p:sum(1 for c in pl[p] if not c&cov))
  for c in pl[p]:
    if not c&cov:asg[p]=c;bt2(cov|c);del asg[p]
bt2(frozenset());print(len(sol2))
a2='|'.join(p+':'+','.join('%d.%d'%(x,y) for x,y in sorted(sol2[0][p],key=lambda q:(q[1],q[0]))) for p in sorted(sol2[0]))
print(a2);save(2,[a1,a2])
