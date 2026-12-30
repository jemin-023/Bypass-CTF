import hashlib, itertools
from collections import Counter, defaultdict
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; g=defaultdict(list)
    for L,x,y in d['probes']: g[L].append((x,y))
    F={}
    for L,pts in g.items():
        c=Counter()
        for (x1,y1),(x2,y2) in itertools.combinations(pts,2):
            if x1==x2: continue
            a=(y1-y2)*pow(x1-x2,-1,p)%p; c[(a,(y1-a*x1)%p)]+=1
        F[L]=c.most_common(1)[0][0]
    S=d['terminal']
    for L in reversed(d['program']):
        a,b=F[L]; S=(S-b)*pow(a,-1,p)%p
    assert hashlib.sha256(str(S).encode()).hexdigest()==d['answer_sha256']
    return str(S)
