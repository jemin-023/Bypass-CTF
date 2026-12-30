import json,itertools,hashlib,numpy as np
g=json.load(open('note16.json'))['evidence'][0]['json'];p=g['p'];P=g['probes']
prs=list(itertools.combinations(range(7),2))
X=np.array([[1]+x+[x[i]*x[j]%p for i,j in prs] for x,_ in P]);y=np.array([v for _,v in P]);n=X.shape[1];rng=np.random.default_rng(1)
for it in range(40000):
    s=rng.permutation(len(P))[:n];A=np.c_[X[s],y[s]].astype(np.int64);ok=True
    for c in range(n):
        k=np.flatnonzero(A[c:,c])
        if not len(k):ok=False;break
        k=k[0]+c;A[[c,k]]=A[[k,c]];A[c]=A[c]*pow(int(A[c,c]),-1,p)%p
        f=A[:,c].copy();f[c]=0;A=(A-np.outer(f,A[c]))%p
    if not ok:continue
    w=A[:,-1];b=int((X@w%p!=y).sum())
    if b<=18:
        a=','.join(map(str,w.tolist()));print(it,b,a,(w[8:]!=0).sum(),hashlib.sha256(a.encode()).hexdigest()==g['answer_sha256']);open('a16.txt','w').write(a);break
