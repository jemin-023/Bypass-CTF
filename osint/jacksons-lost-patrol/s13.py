exec(open('lib.py').read())
J=load(13);A=J[0][0]['json'];C=J[1][0]['json']
a,b=A['first'],A['second'];S=A['substitution'];dl=A['deletion'];ins=A['insertion'];n,m=len(a),len(b)
F=[[0]*(m+1) for _ in range(n+1)];ch=[['']*(m+1) for _ in range(n+1)]
for i in range(n,-1,-1):
    for j in range(m,-1,-1):
        o=[]
        if i<n:o.append((dl[a[i]]+F[i+1][j],'D'))
        if j<m:o.append((ins[b[j]]+F[i][j+1],'I'))
        if i<n and j<m:o.append((S[a[i]][b[j]]+F[i+1][j+1],'M'))
        if o:F[i][j],ch[i][j]=min(o)
i=j=0;s=''
while i<n or j<m:
    c=ch[i][j];s+=c;i+=c!='I';j+=c!='D'
a1=f"{F[0][0]}|{s}"
w=C['weights'];cap=C['capacity'];N=len(w);bad=[set(p) for p in C['incompatibilities']]
import functools
def ok(S_):return sum(w[i] for i in S_)<=cap and not any(p<=set(S_) for p in bad)
valid={}
for mask in range(1,1<<N):
    t=tuple(i for i in range(N) if mask>>i&1)
    if ok(t):valid[mask]=t
@functools.lru_cache(None)
def mn(mask):
    if not mask:return 0
    low=mask&-mask
    return min(1+mn(mask&~v) for v in valid if v&low and v&mask==v)
full=(1<<N)-1;mask=full;res=[]
while mask:
    low=mask&-mask;t=min(t for v,t in valid.items() if v&low and v&mask==v and mn(mask&~v)==mn(mask)-1)
    res.append(t);mask&=~sum(1<<i for i in t)
a2=f"{len(res)}|{';'.join(','.join(map(str,t)) for t in res)}"
finish(13,[a1,a2])
