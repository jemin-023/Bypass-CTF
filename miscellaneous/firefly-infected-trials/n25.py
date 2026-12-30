from lib import *
d=D(25);T=d['transition'];O=d['output']
def f(a,b):
    S={(a,b)};Q=[(a,b,'')]
    for a,b,w in Q:
        if O[a]!=O[b]:return w
        for c in(0,1):
            n=(T[a][c],T[b][c])
            if n not in S:S.add(n);Q.append((*n,w+str(c)))
R=[f(a,b) for a,b in itertools.combinations(range(len(O)),2)]
P=list(itertools.combinations(range(len(O)),2))
ans(25,R) or ans(25,[[a,b,w] for (a,b),w in zip(P,R)]) or ans(25,[[[a,b],w] for (a,b),w in zip(P,R)])
