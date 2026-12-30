import random, hashlib, struct
from notes.gf2 import solve_gf2
def solve(j):
    d=j['evidence'][0]['json']; W=32; T=d['probes']
    F=[x|(1<<W) for x,_ in T]; rng=random.Random(17); rows=[]
    for b in range(W):
        y=[(o>>b)&1 for _,o in T]; best=None
        for it in range(300):
            idx=rng.sample(range(len(T)),45)
            x,rk=solve_gf2([F[i] for i in idx],[y[i] for i in idx],W+1)
            if x is None or rk<W+1: continue
            err=sum(bin(F[i]&x).count('1')%2!=y[i] for i in range(len(T)))
            if best is None or err<best[0]: best=(err,x)
        rows.append(best[1])
    tot=sum(sum(bin(F[i]&rows[b]).count('1')%2!=((T[i][1]>>b)&1) for i in range(len(T))) for b in range(W))
    assert tot<=17, tot
    msg=b''
    for c in d['target']:
        x,rk=solve_gf2([r&((1<<W)-1) for r in rows],[((c>>b)&1)^((rows[b]>>W)&1) for b in range(W)],W)
        assert rk==W; msg+=struct.pack('<I',x)
    s=msg.decode()
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
