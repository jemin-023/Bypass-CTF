import json,zlib,random,itertools
from collections import Counter
g=json.load(open('note11.json'))['evidence'][0]['json'];print({k:v for k,v in g.items() if k not in('examples','ciphertext')})
mon=[0]+[1<<i for i in range(8)]+[(1<<i)|(1<<j) for i,j in itertools.combinations(range(8),2)]
vec=lambda x:sum(1<<k for k,m in enumerate(mon) if x&m==m)
ex=g['examples'];M=len(mon);V=[vec(x) for x,_ in ex];random.seed(2)
coef=[]
for bit in range(8):
    Y=[y>>bit&1 for _,y in ex];best=(999,0)
    for it in range(3000):
        piv={}
        for i in random.sample(range(len(ex)),len(ex)):
            r=V[i]|Y[i]<<M
            while r&((1<<M)-1):
                l=(r&((1<<M)-1)).bit_length()-1
                if l in piv:r^=piv[l]
                else:piv[l]=r;break
            if len(piv)==M:break
        c=0
        for l in range(M):
            r=piv[l];v=r>>M&1
            v^=bin(r&((1<<l)-1)&c).count('1')&1
            c|=v<<l
        e=sum((bin(v&c).count('1')&1)!=y for v,y in zip(V,Y))
        if e<best[0]:best=(e,c)
        if e<=len(ex)*.12 and it>50:break
    print(bit,best[0],it);coef.append(best[1])
P=[sum((bin(vec(x)&c).count('1')&1)<<b for b,c in enumerate(coef)) for x in range(256)]
assert len(set(P))==256
print('sample errors',Counter(bin(P[x]^y).count('1') for x,y in ex))
m=bytes(P.index(c) for c in g['ciphertext']);print(m,zlib.crc32(m)==g['crc32'])
open('a11.txt','w').write(m.decode()+'|'+bytes(P).hex())
