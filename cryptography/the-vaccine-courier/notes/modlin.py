def inv_mat(M,p):
    n=len(M); A=[list(r)+[int(i==j) for j in range(n)] for i,r in enumerate(M)]
    for c in range(n):
        piv=next((r for r in range(c,n) if A[r][c]%p),None)
        if piv is None: return None
        A[c],A[piv]=A[piv],A[c]; iv=pow(A[c][c],-1,p)
        A[c]=[v*iv%p for v in A[c]]
        for r in range(n):
            if r!=c and A[r][c]:
                f=A[r][c]; A[r]=[(a-f*b)%p for a,b in zip(A[r],A[c])]
    return [r[n:] for r in A]
def matmul(A,B,p): return [[sum(a*b for a,b in zip(r,col))%p for col in zip(*B)] for r in A]
def matvec(A,v,p): return [sum(a*b for a,b in zip(r,v))%p for r in A]
