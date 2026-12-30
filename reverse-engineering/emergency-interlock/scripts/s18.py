import json,random
from collections import Counter
g=json.load(open('note18.json'))['evidence'][0]['json'];p=g['modulus'];n=g['order'];T=g['traces']
def solve(A):
    A=[r[:] for r in A]
    for q in range(n):
        k=next((i for i in range(q,n) if A[i][q]%p),None)
        if k is None:return None
        A[q],A[k]=A[k],A[q];v=pow(A[q][q],-1,p);A[q]=[t*v%p for t in A[q]]
        for i in range(n):
            if i!=q:f=A[i][q];A[i]=[(a-f*b)%p for a,b in zip(A[i],A[q])]
    return [r[n] for r in A]
def run(s,w,k):
    s=list(s)
    for _ in range(k):s.append(sum(a*b for a,b in zip(w,reversed(s[-n:])))%p)
    return s[n:]
# windows reaching post-seed index j contain j+1 recorded values; use j=0 rows
rows=[t[:n][::-1]+[t[n]] for t in T];random.seed(1)
for it in range(5000):
    w=solve(random.sample(rows,n))
    if not w:continue
    k=sum(sum(a*b for a,b in zip(w,r))%p==r[n] for r in rows)
    if k>n+5:break
e=Counter(sum(a!=b for a,b in zip(run(t[:n],w,len(t)-n),t[n:])) for t in T);print(it,k,'errors per trace',e)
j=lambda v:','.join(map(str,v));open('a18.txt','w').write(j(w)+'|'+j(run(g['terminal_seed'],w,g['forecast_count'])))
