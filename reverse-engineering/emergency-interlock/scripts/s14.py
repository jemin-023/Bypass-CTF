import json,struct,hashlib
from collections import Counter
g=json.load(open('note14.json'))['evidence'][0]['json'];P=g['probes'];n=len(P);W=32
col=lambda t,k:sum((r[t]>>k&1)<<i for i,r in enumerate(P))
X=[col(0,k) for k in range(W)];Y=[col(1,k) for k in range(W)]
pairs={}
for k in range(1,W):
    d=Y[k]^Y[0];r=sorted((max(c,n-c),a,b,c>n-c) for a in range(W) for b in range(a) for c in [bin(d^X[a]^X[b]).count('1')])
    pairs[k]=r[-1]
    if r[-1][0]<75:print('weak',k,r[-2:])
p0=Counter(z for v in pairs.values() for z in v[1:3]).most_common(1)[0][0]
pi=[p0]+[(set(pairs[k][1:3])-{p0}).pop() for k in range(1,W)];cc=[0]+[int(pairs[k][3]) for k in range(1,W)]
assert sorted(pi)==list(range(W))
clean=[]
for x,y in P:
    v={(y>>k^x>>pi[k]^cc[k])&1 for k in range(W)}
    if len(v)==1:clean.append((x,v.pop()))
print('dropped',n-len(clean))
piv={}
for x,v in clean:
    r=x|1<<32|v<<33
    while r&(2**33-1):
        l=(r&(2**33-1)).bit_length()-1
        if l in piv:r^=piv[l]
        else:piv[l]=r;break
    else:assert not r
print('rank',len(piv));c=0
for l in range(33):
    if l in piv:c|=((piv[l]>>33&1)^(bin(piv[l]&((1<<l)-1)&c).count('1')&1))<<l
L=c&(2**32-1);e=c>>32
sols=set();out=[]
for t in g['target']:
    got=[]
    for par in(0,1):
        x=sum(((t>>k&1)^par^cc[k]^e)<<pi[k] for k in range(W))
        if bin(x&L).count('1')&1==par:got.append(struct.pack('<I',x))
    out.append(got)
print(out)
import itertools
for z in itertools.product(*out):
    m=b''.join(z)
    if hashlib.sha256(m).hexdigest()==g['answer_sha256']:print('OK',m);open('a14.txt','wb').write(m)
