import numpy as np, random
from collections import Counter
def solve(j):
    cal=j['evidence'][0]['json']; A=j['evidence'][1]['json']; B=j['evidence'][2]['json']
    n=8; perm=[]
    for i in range(n):
        c=Counter()
        for fp in cal['feature_pairs']:
            if fp['canonical'].count(fp['sensor_b'][i])==1: c[fp['canonical'].index(fp['sensor_b'][i])]+=1
        perm.append(c.most_common(1)[0][0])
    assert sorted(perm)==list(range(n))
    q=cal['quantum']; gb=[]
    for g in cal['gain_options']:
        for b in range(cal['bias_bounds'][0],cal['bias_bounds'][1]+1):
            bad=sum(((g*r['level']+b)//q)*q!=r['reading'] for r in cal['gain_calibration'])
            if bad<=cal['gain_faults']: gb.append((g,b))
    assert len(gb)==1, gb
    g,b=gb[0]
    X=np.array([[1]+r['features'] for r in A['rows']],float); y=np.array([r['reading'] for r in A['rows']],float)
    rng=random.Random(7); models=set()
    for it in range(3000):
        idx=rng.sample(range(len(y)),9)
        try: c=np.linalg.solve(X[idx],y[idx])
        except np.linalg.LinAlgError: continue
        cr=np.rint(c)
        if np.abs(c-cr).max()>1e-6 or np.abs(cr).max()>27: continue
        models.add(tuple(int(v) for v in cr))
    def Bbad(c):
        bad=[]
        for r in B['rows']:
            f=[0]*n
            for i in range(n): f[perm[i]]=r['features'][i]
            m=c[0]+sum(c[k+1]*f[k] for k in range(n))
            if ((g*m+b)//q)*q!=r['reading']: bad.append(r['id'])
        return bad
    sols=[]
    for c in models:
        abad=[r['id'] for r in A['rows'] if c[0]+sum(c[k+1]*r['features'][k] for k in range(n))!=r['reading']]
        if len(abad)!=A['bad_count']: continue
        bb=Bbad(c)
        if len(bb)==B['bad_count']: sols.append((c,abad,bb))
    assert len(sols)==1, (len(sols),models)
    c,abad,bb=sols[0]
    return ','.join(map(str,c))+'|'+','.join(map(str,perm))+f'|{g},{b}|'+','.join(sorted(abad+bb))
