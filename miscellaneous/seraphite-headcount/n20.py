from lib import *
import random
random.seed(2);J=note(20)['evidence'][0]['json'];C=J['constraints'];V={x for c in C for x in c[:2]};best=(999,)
for _ in range(20000):
    random.shuffle(C);cp={v:(v,0) for v in V};mem={v:[v] for v in V}
    for a,b,d in C:   # pos[b]=pos[a]+d
        ra,oa=cp[a];rb,ob=cp[b]
        if ra==rb:continue
        s=oa+d-ob
        for m in mem[rb]:cp[m]=(ra,cp[m][1]+s)
        mem[ra]+=mem.pop(rb)
    P={v:o for v,(r,o) in cp.items()};e=[c for c in C if P[c[1]]-P[c[0]]!=c[2]]
    if len(e)<best[0]:best=(len(e),P,e)
n,P,e=best;print(n,e);a=','.join(sorted(P,key=lambda v:P[v]));print(sorted(P.values()))
for s in (a,','.join(reversed(a.split(',')))):
    if hashlib.sha256(s.encode()).hexdigest()==J['answer_sha256']:print('sha ok');ans(20,s)
