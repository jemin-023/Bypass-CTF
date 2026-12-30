import json,random
g=json.load(open('note12.json'))['evidence'][0]['json'];p=g['prime'];a,b,f=g['numerator_degree'],g['denominator_degree'],g['faults'];R=g['rows']
def solve(rows):  # N(x) - y*(D_low(x)) = y*x^b
    n=a+1+b;A=[[pow(x,i,p) for i in range(a+1)]+[-y*pow(x,i,p)%p for i in range(b)]+[y*pow(x,b,p)%p] for x,y in rows]
    for c in range(n):
        k=next((i for i in range(c,n) if A[i][c]),None)
        if k is None:return None
        A[c],A[k]=A[k],A[c];v=pow(A[c][c],-1,p);A[c]=[t*v%p for t in A[c]]
        for i in range(n):
            if i!=c and A[i][c]:
                q=A[i][c];A[i]=[(s-q*t)%p for s,t in zip(A[i],A[c])]
    return [r[-1] for r in A]
ev=lambda c,x:sum(k*pow(x,i,p) for i,k in enumerate(c))%p
random.seed(1)
for it in range(20000):
    s=solve(random.sample(R,a+b+1))
    if not s:continue
    N,D=s[:a+1],s[a+1:]+[1]
    bad=sorted(x for x,y in R if ev(N,x)!=y*ev(D,x)%p)
    if len(bad)<=f:break
print(it,len(bad),f)
j=lambda v:','.join(map(str,v));open('a12.txt','w').write('|'.join([j(N),j(D),j(bad)]))
