import random, hashlib
from notes.modlin import inv_mat, matvec
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; P=d['probes']; n=len(P[0][0])
    X=[x+[1] for x,_ in P]; rng=random.Random(11); rows=[]
    for c in range(n):
        y=[o[c] for _,o in P]; best=None
        for it in range(500):
            idx=rng.sample(range(len(P)),n+1); Xi=inv_mat([X[i] for i in idx],p)
            if Xi is None: continue
            w=matvec(Xi,[y[i] for i in idx],p)
            err=sum(sum(a*b for a,b in zip(X[i],w))%p!=y[i] for i in range(len(P)))
            if best is None or err<best[0]: best=(err,w)
        assert best[0]<=5; rows.append(best[1])
    A=[r[:n] for r in rows]; cv=[r[n] for r in rows]; Ai=inv_mat(A,p)
    msg=[]
    for t in d['target']: msg+=matvec(Ai,[(a-b)%p for a,b in zip(t,cv)],p)
    while msg and msg[-1]==0: msg.pop()
    s=bytes(msg).decode()
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
