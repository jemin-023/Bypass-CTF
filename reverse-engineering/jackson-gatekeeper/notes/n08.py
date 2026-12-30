def solve(j):
    d=j['evidence'][0]['json']; C=d['costs']; N=len(C); K=len(C[0])
    nb=[set() for _ in range(N)]
    for a,b in d['edges']: nb[a].add(b); nb[b].add(a)
    lb=[0]*(N+1)
    for v in range(N-1,-1,-1): lb[v]=lb[v+1]+min(C[v])
    best=[10**18,None]; col=[-1]*N
    def dfs(v,cur):
        if cur+lb[v]>=best[0]: return
        if v==N: best[0]=cur; best[1]=col[:]; return
        for c in range(K):
            if all(col[u]!=c for u in nb[v] if u<v):
                col[v]=c; dfs(v+1,cur+C[v][c]); col[v]=-1
    dfs(0,0)
    return f'{best[0]}|'+''.join(map(str,best[1]))
