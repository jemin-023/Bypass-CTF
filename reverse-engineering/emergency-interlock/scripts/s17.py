import json,random,zlib
from collections import Counter
E={e['name']:e['json'] for e in json.load(open('note17.json'))['evidence']};c=E['calibration.json'];g=E['capture.json'];p=c['modulus'];n=6
perm=[Counter(i for l in c['channel_labels'] for i in range(n) if l['canonical'][i]==l['exported'][k]).most_common(1)[0][0] for k in range(n)]
print(perm,sum([l['canonical'][i] for i in perm]!=l['exported'] for l in c['channel_labels']))
def unp(v):
    r=[0]*n
    for k,i in enumerate(perm):r[i]=v[k]
    return r
S=[(s['id'],s['stimulus']+[1],unp(s['exported'])) for s in c['samples']]
def gj(A,m):
    A=[r[:] for r in A]
    for q in range(m):
        k=next((i for i in range(q,m) if A[i][q]%p),None)
        if k is None:return None
        A[q],A[k]=A[k],A[q];v=pow(A[q][q],-1,p);A[q]=[t*v%p for t in A[q]]
        for i in range(m):
            if i!=q:f=A[i][q];A[i]=[(a-f*b)%p for a,b in zip(A[i],A[q])]
    return [r[m:] for r in A]
random.seed(1)
for it in range(20000):
    M=gj([x+y for _,x,y in random.sample(S,7)],7)
    if not M:continue
    bad=sorted(i for i,x,y in S if [sum(x[a]*M[a][b] for a in range(7))%p for b in range(n)]!=y)
    if len(bad)<=c['sample_faults']:break
print(it,bad)
# y_b = sum_a x_a M[a][b] + M[6][b]
fb=g['initial_feedback'];out=[]
for b in g['blocks']:
    y=unp(b);x=gj([[M[a][r] for a in range(n)]+[(y[r]-M[6][r])%p] for r in range(n)],n)
    out+=[(x[a][0]-fb[a])%p for a in range(n)];fb=y
m=''.join(g['alphabet'][v] for v in out);print(m,zlib.crc32(m.encode())==g['crc32'],{k:v for k,v in g.items() if k!='blocks'})
open('a17.txt','w').write(m+'|'+','.join(bad))
