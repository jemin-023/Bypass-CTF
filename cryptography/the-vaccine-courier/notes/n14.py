import random, hashlib
def nullvec(M,p):
    M=[r[:] for r in M]; n=len(M[0]); piv=[]; r=0
    for c in range(n):
        pr=next((i for i in range(r,len(M)) if M[i][c]%p),None)
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]; iv=pow(M[r][c],-1,p); M[r]=[v*iv%p for v in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]: f=M[i][c]; M[i]=[(a-f*b)%p for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
    free=[c for c in range(n) if c not in piv]
    if len(free)!=1: return None
    v=[0]*n; v[free[0]]=1
    for i,c in enumerate(piv): v[c]=(-M[i][free[0]])%p
    return v
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; INF=p; P=d['probes']
    def f(m,x):
        a,b,c,dd=m
        num=(a*x+b)%p if x!=INF else a; den=(c*x+dd)%p if x!=INF else c
        return INF if den==0 else num*pow(den,-1,p)%p
    fin=[(x,y) for x,y in P if x!=INF and y!=INF]
    rng=random.Random(14); best=None
    for it in range(400):
        pts=rng.sample(fin,3)
        m=nullvec([[x,1,(-x*y)%p,(-y)%p] for x,y in pts],p)
        if m is None or (m[0]*m[3]-m[1]*m[2])%p==0: continue
        err=sum(f(m,x)!=y for x,y in P)
        if best is None or err<best[0]: best=(err,m)
    assert best[0]==9, best
    m=best[1]; inv={f(m,x):x for x in range(p+1)}
    s=''.join(chr(inv[t]) for t in d['target'])
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
