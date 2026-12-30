from nb import *
R,D,C=J['register'];n=R['nodes'];Q=[(0,0,0,0)];seen=set();best=None
while Q:
  t,f,b,u=heapq.heappop(Q)
  if (f,b,u) in seen:continue
  seen.add((f,b,u))
  if u==n-1:best=[t,f,b];break
  for a,v,dt,df in R['edges']:
    if a==u and f+df<=R['budget']:heapq.heappush(Q,(t+dt,f+df,b,v))
  if not b and u in R['portals']:
    for v in R['portals']:
      if v!=u:heapq.heappush(Q,(t+4,f,1,v))
m=len(D['durations']);bj=None
for k in range(1<<m):
  t=0;ok=1;pr=0
  for d,i in sorted((D['deadlines'][i],i) for i in range(m) if k>>i&1):
    t+=D['durations'][i];pr+=D['profits'][i]
    if t>d:ok=0;break
  if ok:
    z=(-pr,t,k);bj=z if bj is None or z<bj else bj
c=C['costs'];gr=C['groups'];ba=min((sum(c[i][p[i]] for i in range(8)),p) for p in itertools.permutations(range(8)) if sum(gr[i]==0==gr[p[i]] for i in range(8))==C['quota'])
r=[best,[-bj[0],bj[1],bj[2]],[ba[0],list(ba[1])]];print(r);nsave(0,sha(json.dumps(r,separators=(',',':'))))
