import sys;sys.path.insert(0,'/root')
from lib import *
import random
from collections import Counter,defaultdict
c=load(21,0,'calibration.json');a=load(21,0,'instrument-a.json');b=load(21,0,'instrument-b.json')
print({k:(v if not isinstance(v,list) else (len(v),v[:16])) for k,v in c.items() if k!='feature_pairs'})
for x in(a,b): print({k:v for k,v in x.items() if k!='rows'},len(x['rows']))
C=Counter()
for p in c['feature_pairs']:
    for i in range(8):
        for j in range(8):
            if p['sensor_b'][i]==p['canonical'][j]: C[i,j]+=1
perm=[max(range(8),key=lambda j:C[i,j]) for i in range(8)];print(perm,[C[i,perm[i]] for i in range(8)],len(c['feature_pairs']))
G=c['gain_calibration'];Q=c['quantum'];R=[]
for g in c['gain_options']:
    for bi in range(c['bias_bounds'][0],c['bias_bounds'][1]+1):
        R.append((sum((g*x['level']+bi)//Q*Q==x['reading'] for x in G),g,bi))
R.sort(reverse=True);print(R[:8]);GB=[r[1:] for r in R if r[0]>=len(G)-c['gain_faults']]
A=a['rows'];Bb=b['rows'];P=100003;rnd=random.Random(1);models={}
for it in range(60000):
    s=rnd.sample(A,9)
    x=gsolve([[1]+r['features']+[r['reading']] for r in s],P)
    if x is None: continue
    x=[v if v<P//2 else v-P for v in x]
    if max(map(abs,x))>27: continue
    ok=sum(x[0]+sum(p*q for p,q in zip(x[1:],r['features']))==r['reading'] for r in A)
    if ok>=12 and tuple(x) not in models: models[tuple(x)]=ok;print(it,x,ok)
    if len(models)>=2: break
res=[]
for m in models:
    f=lambda ft:m[0]+sum(p*q for p,q in zip(m[1:],ft))
    for g,bi in GB:
        bad=[]
        for r in Bb:
            cf=[0]*8
            for i,j in enumerate(perm): cf[j]=r['features'][i]
            if (g*f(cf)+bi)//Q*Q!=r['reading']: bad.append(r['id'])
        ba=[r['id'] for r in A if f(r['features'])!=r['reading']]
        print(m,g,bi,len(ba),len(bad))
        if len(ba)==a['bad_count'] and len(bad)==b['bad_count']: res.append(','.join(map(str,m))+'|'+','.join(map(str,perm))+f'|{g},{bi}|'+','.join(sorted(ba+bad)))
print(res)
h=load(21,1,'headers.json');off={}
for md in('amber','obsidian'):
    off[md]=Counter(x['raw']-x['trusted'] for x in h['clock_calibration'] if x['medium']==md).most_common(1)[0][0]
F={md:[(x['raw_time']-off[md],x['fragment']) for x in load(21,1,md+'.json')['fragments']] for md in off};print(off)
val={}
for H in h['headers']:
    for ta,x in F['amber']:
        if abs(ta-H['time'])<=2:
            for tb,y in F['obsidian']:
                if abs(tb-H['time'])<=2:
                    if hashlib.sha256(f"{H['id']}|{H['sequence']}|{H['time']}|{x+y}|{H['parent']}".encode()).hexdigest()==H['digest']: val[H['digest']]=(H,x+y)
print(len(val));cur=h['terminal'];ch=[]
while cur!=h['genesis']: H,p=val[cur];ch.append((H,p));cur=H['parent']
ch=ch[::-1];print([H['sequence'] for H,_ in ch])
r2=','.join(H['id'] for H,_ in ch)+'|'+hashlib.sha256(''.join(p for _,p in ch).encode()).hexdigest()
trysave(21,[res,r2])
