import json,numpy as np,itertools,random
from collections import Counter
E={e['name']:e['json'] for e in json.load(open('note1.json'))['evidence']}
c=E['calibration.json'];A=E['instrument-a.json'];B=E['instrument-b.json']
perm=[Counter(i for p in c['feature_pairs'] for i in range(8) if p['canonical'][i]==p['sensor_b'][k]).most_common(1)[0][0] for k in range(8)]
bad=sum([p['canonical'][i] for i in perm]!=p['sensor_b'] for p in c['feature_pairs']); print(perm,bad)
q=c['quantum'];gb=[(g,b) for g in c['gain_options'] for b in range(c['bias_bounds'][0],c['bias_bounds'][1]+1) if sum((g*r['level']+b)//q*q!=r['reading'] for r in c['gain_calibration'])==c['gain_faults']]
print(gb)
X=np.array([[1]+r['features'] for r in A['rows']]);y=np.array([r['reading'] for r in A['rows']])
found={};random.seed(1)
for _ in range(60000):
    s=random.sample(range(len(y)),9)
    try: w=np.linalg.solve(X[s].astype(float),y[s])
    except Exception: continue
    r=np.rint(w).astype(int)
    if abs(r).max()>27 or abs(w-r).max()>1e-4: continue
    n=int((X@r==y).sum())
    if n>=12: found[tuple(map(int,r))]=n
print(found)
for w,n in found.items():
    if len(y)-n!=A['bad_count']: continue
    for g,b in gb:
        rej=[]
        for r in B['rows']:
            f=[0]*8
            for k,i in enumerate(perm): f[i]=r['features'][k]
            m=w[0]+sum(a*x for a,x in zip(w[1:],f))
            if (g*m+b)//q*q!=r['reading']: rej.append(r['id'])
        print(w,g,b,len(rej),B['bad_count'])
        if len(rej)==B['bad_count']:
            ra=[r['id'] for r,ok in zip(A['rows'],X@np.array(w)==y) if not ok]
            open('a1.txt','w').write(','.join(map(str,w))+'|'+','.join(map(str,perm))+f'|{g},{b}|'+','.join(sorted(ra+rej)))
