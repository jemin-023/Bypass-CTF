import sys,json,random,itertools,numpy as np
d=json.load(open(sys.argv[1])); rows=d['rows']; F=d['features']; Bd=d['bound']
y=np.array([r['output'] for r in rows],float); rng=random.Random(0); res=[]
for i,j in itertools.combinations(range(F),2):
    X=np.array([[1]+r['features']+[r['features'][i]*r['features'][j]] for r in rows],float)
    best=None
    for _ in range(3000):
        S=rng.sample(range(len(rows)),8)
        try: w=np.linalg.solve(X[S],y[S])
        except: continue
        wr=np.round(w)
        if np.abs(w-wr).max()>1e-6 or np.abs(wr).max()>Bd or wr[-1]==0: continue
        g=int((np.abs(X@wr-y)<1e-6).sum())
        if best is None or g>best[0]: best=(g,wr.astype(int))
    if best: res.append((best[0],i,j,list(best[1])))
res.sort(reverse=True); print(res[:3])
g,i,j,w=res[0]
X=np.array([[1]+r['features']+[r['features'][i]*r['features'][j]] for r in rows],float)
bad=sorted(r['id'] for r,v in zip(rows,np.abs(X@np.array(w)-y)>1e-6) if v)
print(len(bad))
ans='%d,%d|'%(i,j)+','.join(map(str,w))+'|'+','.join(bad); print(ans); open('/root/w/a9.txt','w').write(ans)
