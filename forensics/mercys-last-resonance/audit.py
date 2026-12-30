OPS={'sum':lambda x,y:x+y,'difference':lambda x,y:x-y,'product':lambda x,y:x*y,'sum_twice':lambda x,y:x+2*y}
def proj(c,x,m):
    d=len(c)-1
    return sum(ck*x**k*16**(d-k) for k,ck in enumerate(c))%m
def solve_audit(C,rows,NB=24,K=8):
    # cost of a row given choices (i,j) of left/right banks
    def rowcost(r,i,j):
        m=r['modulus']
        v=OPS[r['operation']](proj(C[r['left_bank']][i],r['left_point'],m),proj(C[r['right_bank']][j],r['right_point'],m))%m
        return 0 if v==r['observed'] else r['weight']
    pair={}
    for r in rows:
        a,b=r['left_bank'],r['right_bank']; assert 0<b-a<=2
        t=pair.setdefault((a,b),[[0]*K for _ in range(K)])
        for i in range(K):
            for j in range(K): t[i][j]+=rowcost(r,i,j)
    def pc(a,b,i,j): return pair[(a,b)][i][j] if (a,b) in pair else 0
    # cost added when choosing x_b given x_{b-2}, x_{b-1}
    def step(b,p2,p1,x):
        c=0
        if b>=1: c+=pc(b-1,b,p1,x)
        if b>=2: c+=pc(b-2,b,p2,x)
        return c
    # backward DP: F[b][(p2,p1)] = min cost of choosing x_b..x_{NB-1}
    INF=10**9
    F=[None]*(NB+1); F[NB]={(p2,p1):0 for p2 in range(K) for p1 in range(K)}
    for b in range(NB-1,-1,-1):
        F[b]={}
        for p2 in range(K):
            for p1 in range(K):
                F[b][(p2,p1)]=min(step(b,p2,p1,x)+F[b+1][(p1,x)] for x in range(K))
    best=F[0][(0,0)]
    seq=[]; p2=p1=0
    for b in range(NB):
        target=F[b][(p2,p1)]
        x=next(x for x in range(K) if step(b,p2,p1,x)+F[b+1][(p1,x)]==target)
        seq.append(x); p2,p1=p1,x
    return best,seq
