import sys,json,numpy as np,random
from collections import Counter
D=sys.argv[1]
c=json.load(open(D+'/calibration.json')); A=json.load(open(D+'/instrument-a.json')); B=json.load(open(D+'/instrument-b.json'))
perm=[]
for j in range(8):
    cnt=Counter()
    for fp in c['feature_pairs']:
        for i in range(8):
            if fp['canonical'][i]==fp['sensor_b'][j]: cnt[i]+=1
    perm.append(cnt.most_common(1)[0][0])
print('perm',perm, [ sum(all(fp['sensor_b'][j]==fp['canonical'][perm[j]] for j in range(8)) for fp in [f]) for f in c['feature_pairs']])
q=c['quantum']; best=[]
for g in c['gain_options']:
    for b in range(c['bias_bounds'][0],c['bias_bounds'][1]+1):
        bad=sum(((g*e['level']+b)//q)*q!=e['reading'] for e in c['gain_calibration'])
        best.append((bad,g,b))
best.sort(); print(best[:5])
_,G,BI=best[0]
XA=np.array([[1]+r['features'] for r in A['rows']],float); yA=np.array([r['reading'] for r in A['rows']],float)
models=Counter()
rng=random.Random(1)
for _ in range(4000):
    S=rng.sample(range(len(XA)),9)
    try: w=np.linalg.solve(XA[S],yA[S])
    except: continue
    if np.allclose(w,np.round(w),atol=1e-6):
        w=tuple(int(round(v)) for v in w)
        if max(map(abs,w))<=27:
            fit=int((np.abs(XA@np.array(w)-yA)<1e-6).sum()); models[w]=fit
print(sorted(models.items(),key=lambda kv:-kv[1])[:4])
# B canonical features: canonical[perm[j]] = sensor[j]
def canon(f):
    x=[0]*8
    for j in range(8): x[perm[j]]=f[j]
    return x
for w,fa in models.items():
    w=np.array(w)
    badB=[r['id'] for r in B['rows'] if ((G*int(np.dot(w,[1]+canon(r['features'])))+BI)//q)*q!=r['reading']]
    badA=[r['id'] for r in A['rows'] if int(np.dot(w,[1]+r['features']))!=r['reading']]
    print(list(w),fa,len(badA),len(badB))
    if len(badA)==A['bad_count'] and len(badB)==B['bad_count']:
        ans=','.join(map(str,w))+'|'+','.join(map(str,perm))+'|%d,%d|'%(G,BI)+','.join(sorted(badA+badB))
        print(ans); open('/root/w/a3.txt','w').write(ans)
