import json,hashlib,zlib,itertools
from collections import defaultdict
D=json.load(open('note21.txt'))['evidence'][0]['json']; G=defaultdict(list)
for s,k,p,b,c in D['rows']: G[s].append((k,p,b,c))
A=''
for s in sorted(G):
    k,p0,_,c=G[s][0]; hit=set()
    for b in itertools.product(*[sorted({r[2][i] for r in G[s]}) for i in range(8)]):
        p=p0; o=bytearray()
        for x in b: p=x^p^k; o.append(p)
        if zlib.crc32(o)==c and all(sum(x!=y for x,y in zip(b,r[2]))<=2 for r in G[s]): hit.add(bytes(o))
    print(s,hit); assert len(hit)==1; A+=hit.pop().decode()
ok=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']; print(ok,A)
if ok: open('a21.txt','w').write(A)
