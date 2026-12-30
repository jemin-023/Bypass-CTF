import hashlib, itertools
from collections import Counter
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; P=d['probes']
    for perm in itertools.permutations(range(3)):
        c=Counter()
        for u,v in itertools.combinations(P,2):
            s1,x1,t1=(u[k] for k in perm); s2,x2,t2=(v[k] for k in perm)
            det=(s1*x2-s2*x1)%p
            if det==0: continue
            inv=pow(det,-1,p)
            a=((t1*x2-t2*x1)*inv)%p; b=((s1*t2-s2*t1)*inv)%p
            c[(a,b)]+=1
        (ab,k),=c.most_common(1)
        if k< len(P)*(len(P)-1)//4: continue
        a,b=ab; S=d['terminal']; ia=pow(a,-1,p)
        for x in reversed(d['inputs']): S=((S-b*x)*ia)%p
        if hashlib.sha256(str(S).encode()).hexdigest()==d['answer_sha256']: return str(S)
    raise Exception('n10 failed')
