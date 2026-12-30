from lib2 import *
d=obs(18,0)[0];n=d['vertices'];w=d['diagonal_cost']
V=[[None]*n for _ in range(n)]
for i in range(n-1):V[i][i+1]=(0,())
for L in range(2,n):
    for i in range(n-L):
        j=i+L;b=min(V[i][k][0]+V[k][j][0] for k in range(i+1,j))
        s=min(tuple(sorted(V[i][k][1]+V[k][j][1])) for k in range(i+1,j) if V[i][k][0]+V[k][j][0]==b)
        V[i][j]=(b,s) if L==n-1 else (b+w[i][j],tuple(sorted(s+((i,j),))))
c,s=V[0][n-1];print(c,len(s));c1=f'{c}|'+','.join(f'{a}-{b}' for a,b in s)
d=obs(18,1)[0];n=d['vertices'];Q=[(sum(1<<v for v in q['vertices']),q['left_count']) for q in d['quotas']];best=None
for t in itertools.combinations(range(1,n),d['left_size']-1):
    m=1
    for v in t:m|=1<<v
    if any((m&q).bit_count()!=c for q,c in Q):continue
    k=sum(w for a,b,w in d['edges'] if (m>>a^m>>b)&1)
    if best is None or (k,(0,)+t)<best:best=(k,(0,)+t)
print(best)
multi(18,[c1],[f'{best[0]}|'+','.join(map(str,best[1]))])
