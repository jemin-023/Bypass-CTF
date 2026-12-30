import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter,defaultdict
b=load(38,0,'balances.json');c=load(38,0,'clearing.json');m=load(38,0,'merchant.json');R=c['rates']
def ded(L):
    d={}
    for e in L: assert d.setdefault(e['id'],e)==e
    return d
P,CR,RF=ded(m['events']),ded(c['credits']),ded(m['refunds']);print(len(P),len(CR),len(RF))
of={}
for t in {x['terminal'] for x in c['clock_calibration']}:
    of[t],n=Counter(x['raw']-x['trusted'] for x in c['clock_calibration'] if x['terminal']==t).most_common(1)[0];assert n==5
cv=lambda a,r:(2*R[r][0]*a+R[r][1])//(2*R[r][1])
gp,gc=defaultdict(list),defaultdict(list)
for e in P.values(): gp[e['terminal'],e['auth'],e['rate'],cv(e['minor'],e['rate'])].append((e['time'],e['id']))
for e in CR.values(): gc[e['terminal'],e['auth'],e['rate'],e['settled_minor']].append((e['raw_time']-of[e['terminal']],e['id']))
bal=Counter(b['opening']);M={};off=Counter()
assert set(gp)==set(gc)
for k in gp:
    x,y=sorted(gp[k]),sorted(gc[k]);assert len(x)==len(y)
    for (t,i),(u,j) in zip(x,y): off[u-t]+=1;M[i]=CR[j]['destination']
print(off)
for i,e in P.items(): bal[e['source']]-=e['minor'];bal[M[i]]+=cv(e['minor'],e['rate'])
for r in RF.values(): e=P[r['payment']];bal[e['source']]+=r['minor'];bal[M[e['id']]]-=cv(r['minor'],e['rate'])
D=[(a,v-bal[a]) for a,v in sorted(b['reported_close'].items()) if v!=bal[a]];r=','.join(f'{a}:{d}' for a,d in D);print(len(D),r)
trysave(38,[r,chrono(load(38,1,'chronology.json'))])
