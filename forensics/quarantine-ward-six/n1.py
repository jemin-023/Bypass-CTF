import json
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note1.txt'))['evidence']}
B,C,M=E['balances.json'],E['clearing.json'],E['merchant.json']
def dd(l):
    d={}
    for r in l:
        assert d.setdefault(r['id'],r)==r,r
    return list(d.values())
off=defaultdict(Counter)
for r in C['clock_calibration']: off[r['terminal']][r['raw']-r['trusted']]+=1
print({k:v.most_common() for k,v in off.items()})
off={k:v.most_common(1)[0][0] for k,v in off.items()}
conv=lambda a,r:(2*a*C['rates'][r][0]+C['rates'][r][1])//(2*C['rates'][r][1])
P,K,R=dd(M['events']),dd(C['credits']),dd(M['refunds']); print(len(P),len(K),len(R))
gp,gk=defaultdict(list),defaultdict(list)
for p in P: gp[p['terminal'],p['auth'],p['rate'],conv(p['minor'],p['rate'])].append((p['time'],p['id'],p))
for k in K: gk[k['terminal'],k['auth'],k['rate'],k['settled_minor']].append((k['raw_time']-off[k['terminal']],k['id'],k))
assert gp.keys()==gk.keys()
bal=Counter(B['opening']); m={}; bad=0; ties=0
for g in gp:
    a=sorted(gp[g],key=lambda x:x[:2]); b=sorted(gk[g],key=lambda x:x[:2]); assert len(a)==len(b)
    ties+=len({x[0] for x in a})<len(a) or len({x[0] for x in b})<len(b)
    for x,y in zip(a,b):
        bad+= y[0]-x[0] not in(0,1); p=x[2]; m[p['id']]=(p,y[2]['destination'])
        bal[p['source']]-=p['minor']; bal[y[2]['destination']]+=g[3]
print('groups>1',sum(len(v)>1 for v in gp.values()),'bad dt',bad,'ties',ties)
for r in R:
    p,d=m[r['payment']]; bal[p['source']]+=r['minor']; bal[d]-=conv(r['minor'],p['rate'])
o=[f"{a}:{v-bal[a]}" for a,v in sorted(B['reported_close'].items()) if v!=bal[a]]
print(len(o)); open('a1.txt','w').write(','.join(o)); print(','.join(o))
