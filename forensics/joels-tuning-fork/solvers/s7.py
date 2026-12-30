import json,random,hashlib
d=json.load(open('pages/page07.txt'));o=d['evidence'][0]['json'];p=o['p']
P=o['probes']
def solve(M,v):
    n=len(M);A=[r[:]+[v[i]] for i,r in enumerate(M)]
    for c in range(n):
        piv=next((r for r in range(c,n) if A[r][c]%p),None)
        if piv is None: return None
        A[c],A[piv]=A[piv],A[c];inv=pow(A[c][c],p-2,p)
        A[c]=[x*inv%p for x in A[c]]
        for r in range(n):
            if r!=c and A[r][c]:
                f=A[r][c];A[r]=[(x-f*y)%p for x,y in zip(A[r],A[c])]
    return [A[i][n] for i in range(n)]
rows=[]
random.seed(0)
for i in range(6):
    best=(0,None)
    for _ in range(3000):
        S=random.sample(range(len(P)),7)
        c=solve([P[k][0]+[1] for k in S],[P[k][1][i] for k in S])
        if c is None: continue
        inl=sum((sum(a*b for a,b in zip(c,P[k][0]+[1]))-P[k][1][i])%p==0 for k in range(len(P)))
        if inl>best[0]: best=(inl,c)
    print(i,best[0]);rows.append(best[1])
A=[r[:6] for r in rows];b=[r[6] for r in rows]
out=[]
for y in o['target']:
    x=solve(A,[(yy-bb)%p for yy,bb in zip(y,b)]);out+=x
while out and out[-1]==0: out.pop()
print(out);m=bytes(out).decode();print(m,hashlib.sha256(m.encode()).hexdigest()==o['answer_sha256'])
open('a7.txt','w').write(m)
