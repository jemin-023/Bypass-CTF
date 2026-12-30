import json,numpy as np,itertools
d=json.load(open('pages/page05.txt'));S=d['evidence'][0]['json'];rows=S['rows']
F=np.array([r['features'] for r in rows],float);y=np.array([r['output'] for r in rows],float)
rng=np.random.default_rng(1);sols=set()
for a,b in itertools.combinations(range(6),2):
    X=np.hstack([np.ones((len(F),1)),F,(F[:,a]*F[:,b])[:,None]])
    for _ in range(4000):
        idx=rng.choice(len(F),8,replace=False)
        try: c=np.linalg.solve(X[idx],y[idx])
        except: continue
        cr=np.round(c)
        if np.max(abs(c-cr))>1e-6 or np.max(abs(cr))>S['bound'] or cr[-1]==0: continue
        inl=np.sum(abs(X@cr-y)<1e-9)
        if inl>=len(F)-S['corrupt_rows']: sols.add((a,b,tuple(cr.astype(int)),inl))
print(sols)
for a,b,c,inl in sols:
    X=np.hstack([np.ones((len(F),1)),F,(F[:,a]*F[:,b])[:,None]])
    bad=[rows[i]['id'] for i in np.nonzero(abs(X@np.array(c)-y)>1e-9)[0]]
    ans='%d,%d|%s|%s'%(a,b,','.join(map(str,c)),','.join(sorted(bad)));print(ans);open('a5.txt','w').write(ans)
