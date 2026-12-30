import itertools
from collections import Counter
from notes.n01 import pairs
def isprime(n): return n>1 and all(n%k for k in range(2,int(n**.5)+1))
def solve(j):
    b=j['evidence'][0]['json']; m=j['evidence'][1]['json']
    ps=[q for q in range(b['prime_interval'][0],b['prime_interval'][1]+1) if isprime(q)
        and sum((a*bb+c)%q!=r for a,bb,c,r in b['register_tests'])<=b['register_faults']]
    assert len(ps)==1, ps
    P=ps[0]; c=Counter()
    for (x1,t1),(x2,t2) in itertools.combinations(b['tag_calibration'],2):
        if (x1-x2)%P==0: continue
        g=(t1-t2)*pow(x1-x2,-1,P)%P; c[(g,(t1-g*x1)%P)]+=1
    (g,bias),k=c.most_common(1)[0]
    nb=sum((g*x+bias)%P!=t for x,t in b['tag_calibration']); assert nb==b['tag_faults'], nb
    gi=pow(g,-1,P)
    rows=[((r['tag']-bias)*gi%P,r['pair']) for r in m['rows'] if r.get('pair')]
    f,h,bad=pairs(rows,P,m['degree'],m['corrupted_pairs'])
    return f'{P},{g},{bias}|'+','.join(map(str,f))+'|'+','.join(map(str,h))+'|'+','.join(map(str,sorted(bad)))
