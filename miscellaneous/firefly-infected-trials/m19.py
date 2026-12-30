from lib2 import *
d=obs(19,0)[0];rnd=random.Random(1);mon=[0]+[1<<i for i in range(8)]+[1<<i|1<<j for i in range(8) for j in range(i)];n=len(mon)
f=lambda x:sum(int(x&m==m)<<k for k,m in enumerate(mon));ph=[f(x) for x in range(256)];S=[0]*256
for b in range(8):
    best=(999,0)
    for _ in range(300):
        r=gf2([ph[x]|(y>>b&1)<<n for x,y in rnd.sample(d['examples'],n)],n)
        if r:best=min(best,(sum((ph[x]&r[0]).bit_count()&1!=y>>b&1 for x,y in d['examples']),r[0]))
    print(best[0],end=' ')
    for x in range(256):S[x]|=((ph[x]&best[1]).bit_count()&1)<<b
print(sorted(S)==list(range(256)));m=bytes(S.index(c) for c in d['ciphertext']);print(m,zlib.crc32(m)==d['crc32'])
d=obs(19,1)[0];pr=d['probes'];n=32;out=[0]*len(d['target']);src=[]
for i in range(n):
    e,j,c=min((sum((x>>j^y>>i)&1!=c for x,y in pr),j,c) for j in range(n) for c in(0,1));src.append((e,j,c))
assert sorted(j for _,j,_ in src)==list(range(n));print(max(e for e,_,_ in src))
for t,y in enumerate(d['target']):
    for i,(_,j,c) in enumerate(src):out[t]|=((y>>i&1)^c)<<j
b=b''.join(v.to_bytes(4,'little') for v in out).rstrip(b'\0');print(b,hashlib.sha256(b).hexdigest()==d['answer_sha256'])
multi(19,[m.decode('latin1')+'|'+bytes(S).hex()],[b.decode('latin1')])
