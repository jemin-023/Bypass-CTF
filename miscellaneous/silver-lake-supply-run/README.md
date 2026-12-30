# Silver Lake Supply Run

**Category:** Miscellaneous · **Points:** 150

## Challenge Overview

> A supply convoy attempting to reach Silver Lake vanished during a brutal winter storm. Its surviving route register documents hazardous crossings, limited supplies, delayed departures and a series of difficult logistical decisions. The travelers updated their plans as conditions changed, leaving behind a record of their reasoning.

We are given the route register as a JSON file.

## Initial Insight

The register is a chain of 44 sealed pages, each an algorithm puzzle. Every answer is the key to the next page. A second chain is sealed inside.

## Approach (algorithms, chained decryption)

1. Solve page 1, derive the next key from the answer, and repeat through page 44.
2. Page 44 holds the key to a sealed archive.
3. Inside, pick the best-scoring route through 57 layers within the budget and read one letter per layer. That is the code for the first record.
4. Solve the 19 records.

## Key Derivation & Decryption

Outer pages:

```
key       = SHA-256(compact JSON of the previous answer)
keystream = BLAKE2s(nonce || u32be(i), key = key)
page      = ciphertext XOR keystream, checked against SHA-256
```

Inner records:

```
record_n = zlib.decompress(base85decode(line_n) XOR SHAKE256("WS" || u32be(n) || previous))
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`slp.py`](slp.py)**: outer page decryption

```python
import json,hashlib,struct
J=json.load(open('Silver_Lake_Supply_Run.txt'))
RD={d['number']:d for d in J['remaining_dockets']}
def key(res):return hashlib.sha256(json.dumps(res,separators=(',',':'),ensure_ascii=True).encode()).digest()
def dec(n,res):
  d=RD[n];k=key(res);ct=bytes.fromhex(d['ciphertext']);nn=bytes.fromhex(d['nonce']);st=b'';i=0
  while len(st)<len(ct):st+=hashlib.blake2s(nn+struct.pack('>I',i),key=k,digest_size=32).digest();i+=1
  pt=bytes(a^b for a,b in zip(ct,st))
  return pt if hashlib.sha256(pt).hexdigest()==d['digest'] else None
```

**[`slauto.py`](slauto.py)**: outer chain driver

```python
import sys,os,json;sys.path.insert(0,'/tmp/s')
from slp import *
def SS():
  d={}
  for f in os.listdir('/tmp/s'):
    if f.startswith('sl_') and f.endswith('.py'):d[open('/tmp/s/'+f).readline()[1:].strip()]=f
  return d
cur=J['first_docket'];n=1
if len(sys.argv)>1:n=int(sys.argv[1]);cur=json.load(open(f'/tmp/sl/{n}'))
while True:
  S=SS()
  if cur['record'] not in S:print('UNKNOWN',n,json.dumps(cur)[:3000]);break
  ns={};exec(open('/tmp/s/'+S[cur['record']]).read(),ns);r=ns['solve'](cur['data'])
  json.dump(r,open(f'/tmp/sl/a{n}','w'))
  if n+1 not in RD:print('LAST',n,r);break
  p=dec(n+1,r)
  if p is None:print('FAIL',n,cur['record'],str(r)[:300]);break
  print(n,cur['record'],str(r)[:80])
  n+=1;open(f'/tmp/sl/{n}','wb').write(p)
  try:cur=json.loads(p)
  except Exception:print('NONJSON',p[:300]);break
```

**[`ws_disp.py`](ws_disp.py)**: budgeted route that spells the inner key

```python
import json,sys
from functools import lru_cache
d=json.loads(open('/tmp/sl/out/inner.txt').readline());L=d['layers'];Gl=d['glyphs'];B=d['budget'];n=len(L)
sys.setrecursionlimit(10000);NEG=-10**9
@lru_cache(None)
def g(i,u,b):
  if i==n:return 0
  r=NEG
  for p,v,c,w in L[i]:
    if p==u and c<=b:
      x=g(i+1,v,b-c)
      if x>NEG:r=max(r,x+w)
  return r
u,b=0,B;seq=[0];tot=g(0,0,B)
for i in range(n):
  opts=sorted((v,c,w) for p,v,c,w in L[i] if p==u and c<=b and g(i+1,v,b-c)+w==g(i,u,b))
  v,c,w=opts[0];seq.append(v);u=v;b-=c
print(tot,B-b);print(''.join(Gl[i][seq[i+1]] for i in range(n)))
```

**[`ws.py`](ws.py)**: inner record decryption

```python
import hashlib,zlib,base64,struct,json
lines=open('/tmp/sl/out/inner.txt').read().split('\n')[1:]
R={int(l.split('|')[0]):base64.b85decode(l.split('|',1)[1]) for l in lines if l.strip()}
def dec(seq,prev):
  ct=R[seq];ks=hashlib.shake_256(b'WS'+struct.pack('>I',seq)+prev.encode()).digest(len(ct))
  return zlib.decompress(bytes(a^b for a,b in zip(ct,ks)))
```

**[`sl_edit.py`](sl_edit.py)**: representative page solver: packing-list corrections

```python
#Packing-list corrections
def solve(d):
  A=d['A'];B=d['B'];n,m=len(A),len(B);M=10**9+7;INF=10**9
  D=[[INF]*(m+1) for _ in range(n+1)];Cn=[[0]*(m+1) for _ in range(n+1)];D[0][0]=0;Cn[0][0]=1
  for i in range(n+1):
    for j in range(m+1):
      if i==0 and j==0:continue
      opts=[]
      if i>=1:opts.append((D[i-1][j]+3,Cn[i-1][j]))
      if j>=1:opts.append((D[i][j-1]+3,Cn[i][j-1]))
      if i>=2:opts.append((D[i-2][j]+5,Cn[i-2][j]))
      if j>=2:opts.append((D[i][j-2]+5,Cn[i][j-2]))
      if i>=1 and j>=1:opts.append((D[i-1][j-1]+(0 if A[i-1]==B[j-1] else 4),Cn[i-1][j-1]))
      if i>=2 and j>=2 and A[i-2]==B[j-1] and A[i-1]==B[j-2] and A[i-2]!=A[i-1]:opts.append((D[i-2][j-2]+2,Cn[i-2][j-2]))
      b=min(o[0] for o in opts);D[i][j]=b;Cn[i][j]=sum(c for v,c in opts if v==b)%M
  return [D[n][m],Cn[n][m]]
```

**[`sl_mst.py`](sl_mst.py)**: representative page solver: bridge repair

```python
#Marked bridge repair
import itertools
def solve(d):
  E=d['edges'];n=1+max(max(e[0],e[1]) for e in E);best=None
  for comb in itertools.combinations(range(len(E)),n-1):
    if sum(E[i][3] for i in comb)!=d['red_required']:continue
    p=list(range(n))
    def f(x):
      while p[x]!=x:p[x]=p[p[x]];x=p[x]
      return x
    ok=True
    for i in comb:
      a,b=f(E[i][0]),f(E[i][1])
      if a==b:ok=False;break
      p[a]=b
    if not ok:continue
    c=sum(E[i][2] for i in comb)
    if best is None or c<best[0]:best=(c,list(comb))
  return [best[0],best[1]]
```

Also in the scripts folder:

- [`wsauto.py`](wsauto.py): inner chain driver

> **Not saved:** the step that opens the sealed archive with the key from page 44.

## Puzzle Types

| Page family (outer chain) | Method |
|---|---|
| Shortest routes, turns, portals, bridges | graph search |
| Spanning trees, flows, connected components | classic graph algorithms |
| Travelling-salesman style rounds, depots | exact search |
| Budgets, fuel, crates, quotas | dynamic programming |
| Scheduling, crews, dependencies | exact search |
| Markov chains, matrix powers, games | linear algebra and game solving |

## Result

Every outer page passed its own checksum, and all 19 inner records opened. The last record is the flag.

## Flag

`BYPASS_CTF{0n3_m0r3_m1l3_83f0r3_d4wn}`
