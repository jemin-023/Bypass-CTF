from lib2 import *
d=obs(12,0)[0];n=d['width'];pr=d['probes']
X=[sum((x>>i&1)<<k for k,(x,y) in enumerate(pr)) for i in range(n)];Y=[sum((y>>i&1)<<k for k,(x,y) in enumerate(pr)) for i in range(n)]
one=(1<<len(pr))-1;F=[];bas=[]
def red(v):
    m=0
    for p,b,c in bas:
        if v>>p&1:v^=b;m^=c
    return v,m
def add(v,tag):
    v,m=red(v)
    if v:bas.append((v.bit_length()-1,v,m|1<<tag))
add(one,n)
for i in range(n):
    t=Y[i]^X[i];ok=[]
    for j,k in (itertools.combinations(range(i),2) if i>1 else [(None,None)]):
        v,m=red(t^(X[j]&X[k] if j is not None else 0))
        if not v:ok.append((j,k,m))
    if len(ok)!=1:print(i,ok)
    F.append(ok[0]);add(X[i],i)
b=b''
for y in d['target']:
    x=0
    for i,(j,k,m) in enumerate(F):
        v=(y>>i&1)^((x&m).bit_count()&1)^(m>>n&1)
        if j is not None:v^=(x>>j&1)&(x>>k&1)
        x|=v<<i
    b+=x.to_bytes(3,'little')
print(b);m=b.rstrip(b'\0');print(hashlib.sha256(m).hexdigest()==d['answer_sha256'])
d=obs(12,1)[0];C=d['costs'];n=len(C);A=[[] for _ in C]
for a,q in d['edges']:A[max(a,q)].append(min(a,q))
lb=[0]*(n+1)
for i in range(n-1,-1,-1):lb[i]=lb[i+1]+min(C[i])
best=(10**9,'')
def go(i,c,v):
    global best
    if c+lb[i]>best[0]:return
    if i==n:best=min(best,(c,''.join(map(str,v))));return
    f={v[a] for a in A[i]}
    for k in sorted(set(range(4))-f,key=lambda k:C[i][k]):go(i+1,c+C[i][k],v+[k])
go(0,0,[]);print(best)
multi(12,[m.decode('latin1')],['%d|%s'%best])
