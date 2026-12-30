from lib import *
import random
from itertools import combinations
J=note(10)['evidence'][0]['json'];random.seed(1)
M=[()]+[(i,) for i in range(8)]+list(combinations(range(8),2))
row=[sum(1<<k for k,m in enumerate(M) if all(x>>i&1 for i in m)) for x in range(256)]
F=[]
for b in range(8):
    best=(999,)
    for _ in range(1500):
        E=J['examples'][:];random.shuffle(E);piv={}
        for x,y in E:
            v=row[x]|(y>>b&1)<<37
            for p,r in piv.items():
                if v>>p&1:v^=r
            lo=v&((1<<37)-1)
            if not lo: continue
            p=lo.bit_length()-1
            for k in piv:
                if piv[k]>>p&1:piv[k]^=v
            piv[p]=v
            if len(piv)==37:break
        w=sum(1<<p for p,r in piv.items() if r>>37)
        e=sum(((row[x]&w).bit_count()&1)!=(y>>b&1) for x,y in E)
        best=min(best,(e,w))
        if e<15:break
    print(b,best);F.append(best[1])
S=[sum(((row[x]&F[b]).bit_count()&1)<<b for b in range(8)) for x in range(256)]
print(sorted(S)==list(range(256)));m=bytes(S.index(c) for c in J['ciphertext']);print(m,zlib.crc32(m)==J['crc32'])
ans(10,m.decode()+'|'+bytes(S).hex())
