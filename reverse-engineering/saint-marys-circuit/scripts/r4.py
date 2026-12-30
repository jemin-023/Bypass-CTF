from lib import *
O=sys.argv[1]
d=load(O,4,1)[0]['json']
M=affine(d['probes'],32,17)
a1=b''.join(affinv(M,32,t).to_bytes(4,'little') for t in d['target']).decode('latin1')
print(chk(a1,d) or chk(a1.rstrip('\0 '),d)); 
d=load(O,4,3)[0]['json']
ops=sorted({i[0] for t in d['probes'] for i in t[1]});print(ops)
def fwd(r,i,m):
    o,a,b,c=i;k=m[o]
    r[a]=(r[a]+r[b])&255 if r[b]%k<r[c]%k else r[a]^r[c]
S=[]
for p in itertools.permutations([3,5,7,11],len(ops)):
    m=dict(zip(ops,p));ok=1
    for b,ins,af in d['probes']:
        r=list(b)
        for i in ins:fwd(r,i,m)
        if r!=af:ok=0;break
    if ok:S.append(m)
print(S);m=S[0];r=list(d['terminal'])
for o,a,b,c in reversed(d['program']):
    k=m[o]
    r[a]=(r[a]-r[b])&255 if r[b]%k<r[c]%k else r[a]^r[c]
a2=bytes(r).hex();chk(a2,d);save(O,4,a1,a2)
