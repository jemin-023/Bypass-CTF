from lib import *;import sys;from functools import lru_cache
sys.setrecursionlimit(10000)
A=load(33);G=A[0][1]['gate-experiments.json']
sched={}
for g in G['gates']:
  best=[]
  for p in range(G['period_range'][0],G['period_range'][1]+1):
    for a in range(p):
      for s in range(1,p):
        bad=sum(((t-a)%p<s)!=bool(v) for t,v in g['observations'])
        best.append((bad,p,a,s))
  best.sort();print(g['gate'],best[:3],g['faults']);sched[g['gate']]=best[0][1:]
def route(net,gate):
  nodes=net['nodes'];ix={n:i for i,n in enumerate(nodes)};last=len(nodes)-1
  out={}
  for e in net['edges']:out.setdefault(ix[e[1]],[]).append(e)
  assert all(ix[e[2]]>ix[e[1]] for e in net['edges'])
  c1,c2=ix[net['checkpoints'][0]],ix[net['checkpoints'][1]]
  @lru_cache(None)
  def best(v,t,en,rk,cp,vs,mask,lc):
    # cp bits: 1=c1 visited,2=c2 visited ; vs:0 none,1 available,2 used
    if v==last:
      if cp==3 and vs==2 and mask==15:return (0,t,(),'')
      return None
    res=None
    for e in out.get(v,[]):
      eid,_,dst,toll,dur,ene,risk,col=e[:8];p,a,s=gate(e)
      d=t
      while (d-a)%p>=s:d+=1
      arr=d+dur;ne=en+ene;nr=rk+risk
      if arr>net['deadline'] or ne>net['energy'] or nr>net['risk']:continue
      w=ix[dst];ncp=cp|(1 if w==c1 else 0)|(2 if w==c2 else 0)
      if w==c2 and not cp&1 and net.get('ordered'):continue
      fee=net['change_fee'] if lc>=0 and lc!=col else 0
      for use in ((0,1) if vs==1 and col==net['permit_color'] else (0,)):
        tl=max(0,toll-net['permit_discount']) if use else toll
        nvs=2 if use else vs
        if w==c1 and nvs==0:nvs=1
        sub=best(w,arr,ne,nr,ncp,nvs,mask|1<<col,col)
        if sub is None:continue
        cand=(tl+fee+sub[0],sub[1],(w,)+sub[2],eid if use else sub[3])
        if res is None or cand<res:res=cand
    return res
  vs0=1 if 0==c1 else 0
  r=best(0,0,0,0,(1 if 0==c1 else 0)|(2 if 0==c2 else 0),vs0,0,-1)
  return '>'.join(nodes[i] for i in (0,)+r[2])+'|%s|%d|%d'%(r[3],r[0],r[1])
n1=A[0][1]['network.json']
r1=route(n1,lambda e:sched[e[8]])
a1=';'.join('%s:%d,%d,%d'%(g,*sched[g]) for g in sorted(sched))+'|'+r1;print(a1)
n2=dict(A[1][1]['network.json']);n2['ordered']=True
a2=route(n2,lambda e:tuple(e[8:11]));print(a2)
save(33,[a1,a2])
