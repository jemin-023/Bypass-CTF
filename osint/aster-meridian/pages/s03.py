from lib import *;from collections import Counter
A=load(3);o=A[0][1]['observations.json']
P=o['probes'];perm=[];mask=0
for j in range(32):
  best=max(((sum(((x>>i)^(y>>j)^m)&1==0 for x,y in P),i,m) for i in range(32) for m in(0,1)))
  perm.append(best[1]);mask|=best[2]<<j
  if best[0]<len(P)-9:print('weak',j,best[0])
inv=lambda y:sum((((y>>j)^(mask>>j))&1)<<perm[j] for j in range(32))
a1=b''.join(inv(y).to_bytes(4,'little') for y in o['target']).decode();print(repr(a1),sha(a1)==o['answer_sha256'])
c=A[1][1]['clock-register.json'];print({k:v for k,v in c.items() if k not in('calibration','events')})
dev=sorted({x['device'] for x in c['calibration']});par={}
for d in dev:
  cal=[(x['reference'],x['raw']) for x in c['calibration'] if x['device']==d]
  best=[]
  for g in c['gain_options']:
    for p in range(c['step_period_bounds'][0],c['step_period_bounds'][1]+1):
      cn=Counter(r-g*t-t//p for t,r in cal)
      b,n=cn.most_common(1)[0]
      if c['bias_bounds'][0]<=b<=c['bias_bounds'][1]:best.append((n,g,b,p))
  best.sort(reverse=True);print(d,len(cal),best[:3]);par[d]=best[0][1:]
ev=[]
for e in c['events']:
  g,b,p=par[e['device']];r=e['raw']
  t=int((r-b)/(g+1/p))-20;f=lambda t:g*t+b+t//p
  while f(t)<r:t+=1
  if f(t)!=r:print('nomatch',e)
  ev.append((t,e['id']))
ev.sort();assert len({t for t,_ in ev})==len(ev)
a2=','.join(i for _,i in ev)+'|'+';'.join('%s:%d,%d,%d'%(d,*par[d]) for d in dev);print(a2[-200:])
save(3,[a1,a2])
