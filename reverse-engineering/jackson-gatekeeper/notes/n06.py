import random, zlib
from notes.gf2 import solve_gf2
def solve(j):
    d=j['evidence'][0]['json']; W=d['width']
    mons=[()]+[(i,) for i in range(W)]+[(i,k) for i in range(W) for k in range(i+1,W)]
    def feat(x):
        m=0
        for t,mon in enumerate(mons):
            if all(x>>i&1 for i in mon): m|=1<<t
        return m
    ex=d['examples']; F=[feat(a) for a,_ in ex]
    rng=random.Random(3); anf=[]
    for bit in range(W):
        y=[b>>bit&1 for _,b in ex]; best=None
        for it in range(400):
            idx=rng.sample(range(len(ex)),60)
            x,rk=solve_gf2([F[i] for i in idx],[y[i] for i in idx],len(mons))
            if x is None or rk<len(mons): continue
            err=sum(bin(F[i]&x).count('1')%2!=y[i] for i in range(len(ex)))
            if best is None or err<best[0]: best=(err,x)
        anf.append(best[1])
    def f(x):
        fx=feat(x); return sum(((bin(fx&anf[b]).count('1')&1)<<b) for b in range(W))
    perm=[f(x) for x in range(256)]
    assert sorted(perm)==list(range(256))
    # sample errors must be single bit
    for a,b in ex: assert bin(f(a)^b).count('1')<=1
    inv={v:k for k,v in enumerate(perm)}
    msg=bytes(inv[c] for c in d['ciphertext'])
    assert zlib.crc32(msg)==d['crc32']
    return msg.decode()+'|'+bytes(perm).hex()
