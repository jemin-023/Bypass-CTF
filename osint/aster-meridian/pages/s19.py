from lib import *;from collections import Counter,defaultdict
A=load(19);B=A[0][1]['balances.json'];CL=A[0][1]['clearing.json'];M=A[0][1]['merchant.json']
def dedup(L):
  d={}
  for e in L:
    k=e['id']
    if k in d and d[k]!=e:print('conflict',k)
    d[k]=e
  return list(d.values())
pay=dedup(M['events']);cr=dedup(CL['credits']);rf=dedup(M['refunds']);print(len(pay),len(cr),len(rf))
off={}
for t in {c['terminal'] for c in CL['clock_calibration']}:
  off[t]=Counter(c['raw']-c['trusted'] for c in CL['clock_calibration'] if c['terminal']==t).most_common(1)[0][0]
R=CL['rates'];conv=lambda r,a:(2*R[r][0]*a+R[r][1])//(2*R[r][1])
G=defaultdict(lambda:[[],[]])
for p in pay:G[(p['terminal'],p['auth'],p['rate'],conv(p['rate'],p['minor']))][0].append(p)
for c in cr:G[(c['terminal'],c['auth'],c['rate'],c['settled_minor'])][1].append(c)
match={};badm=0
for k,(ps,cs) in G.items():
  ps.sort(key=lambda p:(p['time'],p['id']));cs.sort(key=lambda c:(c['raw_time']-off[c['terminal']],c['id']))
  if len(ps)!=len(cs):print('count mismatch',k,len(ps),len(cs));continue
  for p,c in zip(ps,cs):
    ct=c['raw_time']-off[c['terminal']]
    if ct-p['time'] not in(0,1):badm+=1
    match[p['id']]=c
print('matched',len(match),'time-bad',badm)
bal=dict(B['opening']);P={p['id']:p for p in pay}
for p in pay:
  c=match[p['id']];bal[p['source']]-=p['minor'];bal[c['destination']]+=c['settled_minor']
for r in rf:
  p=P[r['payment']];c=match[p['id']];bal[p['source']]+=r['minor'];bal[c['destination']]-=conv(p['rate'],r['minor'])
diff=sorted((a,B['reported_close'][a]-bal[a]) for a in bal if B['reported_close'][a]!=bal[a]);print(len(diff),diff)
a1=','.join('%s:%d'%x for x in diff)
T=A[1][1]['tracks.json'];x0,y0=T['anchored_position'];F=T['frames'];sols=[]
pts=[set(map(tuple,f['points'])) for f in F]
pos=lambda x0,v,a,t:x0+v*t+a*t*(t-1)//2
for vx in range(-20,21):
  for ax in range(-3,4):
    for vy in range(-20,21):
      for ay in range(-3,4):
        if all((pos(x0,vx,ax,f['tick']),pos(y0,vy,ay,f['tick'])) in s for f,s in zip(F,pts)):sols.append((vx,vy,ax,ay))
print(sols);vx,vy,ax,ay=sols[0]
a2='%d,%d,%d,%d,%d,%d|'%(x0,y0,vx,vy,ax,ay)+';'.join('%d,%d'%(pos(x0,vx,ax,f['tick']),pos(y0,vy,ay,f['tick'])) for f in F)
print(a2);save(19,[a1,a2])
