import json,hashlib
from collections import defaultdict
D=json.load(open('note20.txt'))['evidence'][0]['json']; p=D['p']; X=dict(D['lane_calibration']); S=defaultdict(list)
for s,l,v in D['packets']: S[s].append((X[l],v))
def solve(P):
    M=[[pow(x,k,p) for k in range(6)]+[v] for x,v in P[:6]]
    for i in range(6):
        r=next(r for r in range(i,6) if M[r][i]); M[i],M[r]=M[r],M[i]; q=pow(M[i][i],-1,p); M[i]=[a*q%p for a in M[i]]
        for r in range(6):
            if r!=i: f=M[r][i]; M[r]=[(a-f*b)%p for a,b in zip(M[r],M[i])]
    c=[r[6] for r in M]; assert all(sum(k*pow(x,i,p) for i,k in enumerate(c))%p==v for x,v in P),'extra point mismatch'
    return c
B=[solve(S[s]) for s in sorted(S)]
for f in (B,[b[::-1] for b in B]):
    A=''.join(map(chr,sum(f,[]))); ok=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']; print(ok,A)
    if ok: open('a20.txt','w').write(A)
