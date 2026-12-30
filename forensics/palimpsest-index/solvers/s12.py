import sys;sys.path.insert(0,'/root')
from lib import *
import zlib,base64
from itertools import permutations
o=load(12,0);w=o['weights'];n=len(w)
def half(ix):
    r=[(0,0,0,0)]
    for i in ix: r+=[(m|1<<i,c+1,s+w[i],k+(i+1)**3) for m,c,s,k in r]
    return r
d={(c,s,k):m for m,c,s,k in half(range(17))}
A=[]
for m,c,s,k in half(range(17,n)):
    q=d.get((15-c,o['sum']-s,o['check']-k))
    if q is not None:
        a=','.join(str(i) for i in range(n) if (m|q)>>i&1)
        if chk(o,a): A.append(a)
print(A)
o=load(12,1,'card.json');R=load(12,1,'records.json');std='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';M={}
for e in o['examples']:
    for a,b in zip(base64.b32encode(bytes.fromhex(e['raw'])).decode().rstrip('='),e['encoded']): assert M.setdefault(b,a)==a
g={r['order']:r['content'] for r in R if zlib.crc32(r['content'].encode())==r['crc32']};s=''.join(g[k] for k in sorted(g));print(sorted(g),len(M),set(s)-set(M))
miss=sorted(set(s)-set(M))
for p in permutations(set(std)-set(M.values()),len(miss)):
    m2={**M,**dict(zip(miss,p))};t=''.join(m2[c] for c in s);t+='='*(-len(t)%8);b=base64.b32decode(t)
    if hashlib.sha256(b).hexdigest()==o['archive_sha256']: a=b[256:304].decode();print(a);trysave(12,[A,a])
