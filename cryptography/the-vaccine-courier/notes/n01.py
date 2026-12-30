import random, itertools
from notes.poly import interp, ev
def solve(j):
    d=j['evidence'][0]['json']
    rows=[(r['x'],r['unordered_pair']) for r in d['rows'] if r['unordered_pair']]
    f,g,bad=pairs(rows,d['modulus'],d['degree_each'],d['bad_pairs'])
    return ','.join(map(str,f))+'|'+','.join(map(str,g))+'|'+','.join(map(str,sorted(bad)))
def pairs(rows,P,D,NB):
    S=[(x,(a+b)%P) for x,(a,b) in rows]
    rng=random.Random(2); sc=None
    for it in range(5000):
        c=interp(rng.sample(S,D+1),P)
        bad=[x for x,v in S if ev(c,x,P)!=v]
        if len(bad)==NB: sc=c; break
    assert sc
    good=[(x,pr) for x,pr in rows if x not in bad]
    base=good[:D+1]; sols=set()
    for choice in itertools.product((0,1),repeat=D):
        pts=[(base[0][0],base[0][1][0])]+[(x,pr[ch]) for (x,pr),ch in zip(base[1:],choice)]
        f=interp(pts,P)
        if all(ev(f,x,P) in pr for x,pr in good):
            g=[(a-b)%P for a,b in zip(sc,f)]
            if all(sorted([ev(f,x,P),ev(g,x,P)])==sorted(pr) for x,pr in good):
                sols.add(tuple(sorted([tuple(f),tuple(g)])))
    assert len(sols)==1, sols
    f,g=sols.pop()
    assert f[-1]!=0 and g[-1]!=0 and f[-1]!=g[-1]
    return f,g,bad
