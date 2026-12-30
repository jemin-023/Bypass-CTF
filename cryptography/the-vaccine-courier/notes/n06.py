import random
from notes.gf2 import solve_gf2
def solve(j):
    d=j['evidence'][0]['json']; W=d['width']; T=d['traces']
    F=[x|(1<<W) for x,_ in T]  # constant term as bit W
    rng=random.Random(6); rows=[]
    for b in range(W):
        y=[(o>>b)&1 for _,o in T]; best=None
        for it in range(600):
            idx=rng.sample(range(len(T)),30)
            x,rk=solve_gf2([F[i] for i in idx],[y[i] for i in idx],W+1)
            if x is None or rk<W+1: continue
            err=sum(bin(F[i]&x).count('1')%2!=y[i] for i in range(len(T)))
            if best is None or err<best[0]: best=(err,x)
            if err<=d['max_faults_per_output_bit'] and it>50: break
        assert best[0]<=d['max_faults_per_output_bit']
        rows.append(best[1])
    out=[]
    for c in d['capture']:
        # solve sum_k M[b][k] x_k = c_b ^ const_b
        x,rk=solve_gf2([r&((1<<W)-1) for r in rows],[((c>>b)&1)^((rows[b]>>W)&1) for b in range(W)],W)
        assert rk==W
        out.append(format(x,'05x'))
    return ','.join(out)
