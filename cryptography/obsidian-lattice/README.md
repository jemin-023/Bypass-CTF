# Obsidian Lattice

**Category:** Cryptography · **Points:** 200

## Challenge Overview

A JSON file with an opening "bench" of measurements and an archive of 55 hex-encoded encrypted records.

## Initial Insight

The opening key is hidden in pairs of polynomials. Each sample leaks two values, one from each polynomial of a pair, after disguising maps. The records behind it use the same chain design as Winter Protocol.

## Approach (mathematical: robust fitting and polynomial square roots)

1. Recover the prime from the register tests: `p = 65539`.
2. For each stream, fit the affine tag map and affine export map from the calibration rows, ignoring the corrupted ones.
3. Each sample exports a disguised sum and product. Undoing the maps and taking a square root gives `x` and an unordered pair `(u, v) = (P(x), Q(x))` with `P`, `Q` of degree 9.
4. Fit the sum and product, which do not depend on the order:

```
S(x) = P(x) + Q(x)        (degree 9)
N(x) = P(x) · Q(x)        (degree 18)
(P - Q)^2 = S^2 - 4N
```

5. Take the polynomial square root `T = P - Q`. Then `P = (S + T)/2` and `Q = (S - T)/2`.

## Key Derivation & Decryption

The dispatch key is all recovered coefficients packed as big-endian u16, with a length and a CRC32. The CRC matched. Record `k` then opens with

```
keystream = SHAKE256("OL" || u32be(k) || previous)
plain     = zlib.decompress(record XOR keystream)
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`ol1.py`](ol1.py)**: recovers the polynomials and the dispatch key

```python
from g import *
J=json.load(open('Obsidian_Lattice.json'));p=65539
def aff(P):
  b=(0,)
  for (x1,y1),(x2,y2) in itertools.combinations(P,2):
    if (x1-x2)%p:
      g_=(y1-y2)*pow(x1-x2,-1,p)%p;k=(y1-g_*x1)%p;b=max(b,(sum((g_*x+k-y)%p==0 for x,y in P),g_,k))
  return b
pw=lambda x,n:[pow(x,i,p) for i in range(n+1)];ev=lambda c,x:sum(v*pow(x,i,p) for i,v in enumerate(c))%p
def best(E,n,tr=3000):
  b=(0,)
  for _ in range(tr):
    z=msolve(*map(list,zip(*random.sample(E,n))),p)
    if z:b=max(b,(sum(ev(z,x)==y for x,y in [(a[1],c) for a,c in E]),z))
  return b
d=J['degree'];polys=[];random.seed(1)
for st in J['streams']:
  C=st['calibration'];T=aff([(c[0],c[1]) for c in C]);X=aff([(c[2],c[3]) for c in C]);print(T,X)
  inv=lambda v,m:(v-m[2])*pow(m[1],-1,p)%p
  W=[]
  for t,s_,r in st['samples']:
    U=inv(s_,X);Pr=inv(r,X);D=(U*U-4*Pr)%p;z=pow(D,(p+1)//4,p)
    if z*z%p==D:u=(U+z)*pow(2,-1,p)%p;W.append((inv(t,T),u,(U-u)%p))
  print('pairs',len(W))
  n,S=best([(pw(x,d),(u+v)%p) for x,u,v in W],d+1);good=[w for w in W if ev(S,w[0])==(w[1]+w[2])%p];bad=sorted(w[0] for w in W if w not in good);print('sum fit',n,len(W))
  P=msolve([pw(x,2*d) for x,_,_ in good],[u*v%p for _,u,v in good],p);print(all(ev(P,x)==u*v%p for x,u,v in good))
  Tq=psqrt([(sum(S[i]*S[k-i] for i in range(max(0,k-d),min(d,k)+1))-4*P[k])%p for k in range(2*d+1)],p);h=pow(2,-1,p)
  f=sorted([[(a+b)*h%p for a,b in zip(S,Tq)],[(a-b)*h%p for a,b in zip(S,Tq)]]);print(all({ev(f[0],x),ev(f[1],x)}=={u,v} for x,u,v in good),bad);polys.append(f)
json.dump(polys,open('/tmp/w/olpolys.json','w'))
co=[c for s in polys for f in s for c in f];raw=b''.join(struct.pack('>H',c) for c in co);print(len(raw),raw.hex())
for order in([c for s in polys for f in s for c in f],):
  b=raw;L=struct.unpack('>H',b[:2])[0];print(L,b[2:2+L],zlib.crc32(b[2:2+L])==struct.unpack('>I',b[2+L:6+L])[0] if L<len(b)-6 else 'len?')
```

**[`olp.py`](olp.py)**: record decryption

```python
import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
EN=json.load(open('Obsidian_Lattice.json'))['archive']['entries']
def wop(n,prev):
  c=bytes.fromhex(EN[n-1]);k=hashlib.shake_256(b'OL'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
```

**[`w_ring.py`](w_ring.py)**: representative solver: composite-ring cipher

```python
#Composite-Ring Cipher
from g import *
def solve(o):
  j=o[0]['json'];m=j['modulus'];P=j['probes'];n=6;R=[];random.seed(1)
  for i in range(n):
    E=[(x+[1],y[i]) for x,y in P];b=(0,)
    for _ in range(3000):
      z=msolve2(*map(list,zip(*random.sample(E,n+1))),m)
      if z:
        c=sum((sum(a*w for a,w in zip(x,z))-y)%m==0 for x,y in E)
        if c>b[0]:b=(c,z)
    R.append(b[1]);print(i,b[0])
  out=b''
  for t in j['target']:
    x=msolve2([r[:n] for r in R],[(t[i]-R[i][n])%m for i in range(n)],m);out+=b''.join(struct.pack('>H',v) for v in x)
  return out.rstrip(b'\0').decode('latin1')
```

**[`w_gf.py`](w_gf.py)**: representative solver: GF(2^8) affine bus

```python
#Extension Field Bus
from g import *
EXP=[0]*512;LOG=[0]*256;x=1
for i in range(255):
  EXP[i]=x;LOG[x]=i;x^=x<<1;x^=0x11b if x&0x100 else 0
for i in range(255,512):EXP[i]=EXP[i-255]
mul=lambda a,b:0 if a==0 or b==0 else EXP[LOG[a]+LOG[b]]
inv=lambda a:EXP[255-LOG[a]]
def gsolve(A,b):
  n=len(A[0]);R=[list(r)+[z] for r,z in zip(A,b)];k=0
  for c in range(n):
    z=next((i for i in range(k,len(R)) if R[i][c]),None)
    if z is None:return None
    R[k],R[z]=R[z],R[k];v=inv(R[k][c]);R[k]=[mul(q,v) for q in R[k]]
    for i in range(len(R)):
      if i!=k and R[i][c]:w=R[i][c];R[i]=[q^mul(w,u) for q,u in zip(R[i],R[k])]
    k+=1
  if any(r[-1] for r in R[n:]):return None
  return [R[i][-1] for i in range(n)]
def solve(o):
  j=o[0]['json'];P=j['probes'];n=len(P[0][0]);random.seed(1);R=[]
  # check gen: 3 is generator for 0x11b
  for i in range(n):
    E=[(x+[1],y[i]) for x,y in P];b=(0,)
    for _ in range(2000):
      s=random.sample(E,n+1);z=gsolve([a for a,_ in s],[c for _,c in s])
      if z:
        c=0
        for a,y in E:
          t=0
          for u,v in zip(a,z):t^=mul(u,v)
          c+=t==y
        if c>b[0]:b=(c,z)
    R.append(b[1]);print(i,b[0])
  out=[]
  for t in j['target']:out+=gsolve([r[:n] for r in R],[t[i]^R[i][n] for i in range(n)])
  return bytes(out).rstrip(b'\0').decode('latin1')
```

Also in the scripts folder:

- [`oauto.py`](oauto.py): chain driver

## Puzzle Types

| Puzzle type | Method |
|---|---|
| Packed-instruction oracle | recover the instruction packing from samples |
| Composite-ring cipher | robust affine fit modulo a composite |
| Parity-coupled permutation | permutation recovery with parity |
| GF(2^8) affine bus | Gaussian elimination in GF(256) |
| Other records | types from the earlier chains |

## Result

All 55 records are solved, and the last one holds the flag.

## Flag

`BYPASS_CTF{obsidian_lattice_585116ffe1087faf5185db9c00b2f23a}`
