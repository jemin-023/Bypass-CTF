from lib import *
J=note(15)['evidence'][0]['json'];C=J['costs'];n=len(C);A=[[] for _ in C]
for a,b in J['edges']:A[max(a,b)].append(min(a,b))
lb=[sum(min(c) for c in C[i:]) for i in range(n+1)];best=(10**9,'');v=[]
def rec(i,w):
    global best
    if w+lb[i]>best[0]:return
    if i==n:best=min(best,(w,''.join(map(str,v))));return
    for c in range(4):
        if all(v[a]!=c for a in A[i]):v.append(c);rec(i+1,w+C[i][c]);v.pop()
rec(0,0);print(best);ans(15,f'{best[0]}|{best[1]}')
