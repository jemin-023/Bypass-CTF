# Boston Ash Archive

**Category:** Forensics · **Points:** 150

## Challenge Overview

A damaged SQLite database that turns out to be three databases nested inside one another, with a sealed evidence store at the end.

## Initial Insight

Every layer stores trusted hashes, so each repair can be proved correct before moving on.

## Approach (data recovery)

1. **Sector volume.** Pages are Reed-Solomon coded over GF(256) across 12 stations, behind an affine address map and a permuted, masked byte bus. Rebuilding every stripe against its SHA-256 gave a second SQLite file.
2. **Journal.** Each page is a chain of XOR deltas. Following each chain to its trusted digest gave a third SQLite file.
3. **32 damaged blocks.** Each uses a different damage model, including mixed compression, Burrows-Wheeler, Huffman, NRZI with bit stuffing, Gray code, move-to-front, Merkle trees and prime-field erasure codes. All 32 passed their CRC.
4. **Token.** XORing the 32 shares gives the token that unseals the evidence.
5. **Evidence.** A journal gives the opening key for 20 chained records, two puzzles each.

## Key Derivation & Decryption

```
token     = XOR of the 32 recovered block shares
keystream = SHAKE256("BI" || u32be(n) || previous)
record_n  = zlib.decompress(cipher_n XOR keystream)
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`bo.py`](bo.py)**: layer 1: the Reed-Solomon sector volume

```python
import sys;sys.path.insert(0,'/tmp/s')
from g import *
from w_gf import mul,inv,gsolve
import sqlite3
def vol(path):
  c=sqlite3.connect(f'file:{path}?mode=ro',uri=True);v=json.loads(c.execute("select value from volume").fetchone()[0]);m=v['address_modulus']
  AP=c.execute("select logical,tag from address_probe").fetchall();b=(0,)
  for (s1,t1),(s2,t2) in itertools.combinations(AP,2):
    if (s1-s2)%m:
      a=(t1-t2)*pow(s1-s2,-1,m)%m;bb=(t1-a*s1)%m;b=max(b,(sum((a*s+bb-t)%m==0 for s,t in AP),a,bb))
  _,a,bb=b;ia=pow(a,-1,m);print('addr',b[0],len(AP))
  FP=c.execute("select station,power,value from field_probe").fetchall();X={}
  def pw(x,j):
    r=1
    for _ in range(j):r=mul(r,x)
    return r
  for st in sorted({r[0] for r in FP}):
    X[st]=max(range(1,256),key=lambda x:sum(pw(x,j)==val for s,j,val in FP if s==st))
  print('x',X,len(set(X.values())))
  BP=c.execute("select logical,physical from bus_probe").fetchall();W=len(BP[0][0]);pm=[];mk=[]
  for i in range(W):
    z=max((sum(l[p]^mm^i==ph[i] for l,ph in BP),p,mm) for p in range(W) for mm in range(256));pm.append(z[1]);mk.append(z[2])
  print('bus',pm,mk)
  H={t:d for t,d in c.execute("select tag,digest from stripe_hash")};L=v['stripe_data_lanes'];LB=v['lane_bytes'];S={}
  rows=collections.defaultdict(lambda:collections.defaultdict(list))
  for t,st,cp,body,ck in c.execute("select tag,station,copy,body,checksum from sectors"):
    if zlib.crc32(body)!=ck:continue
    lg=bytearray(len(body))
    for k in range(len(body)):
      ws=k-k%W;i=k%W;lg[ws+pm[i]]=body[k]^mk[i]^((t*17+st*11+ws+i)&255)
    if bytes(lg) not in rows[t][st]:rows[t][st].append(bytes(lg))
  for t in H:
    found=None
    opts=[(st,b) for st,l in rows[t].items() for b in l]
    for comb in itertools.combinations(opts,L):
      if len({st for st,_ in comb})<L:continue
      xs=[X[st] for st,_ in comb];A=[[pw(x,j) for j in range(L)] for x in xs]
      lanes=[bytearray(LB) for _ in range(L)]
      # solve per column
      ok=True
      for col in range(LB):
        z=gsolve(A,[b[col] for _,b in comb])
        if z is None:ok=False;break
        for j in range(L):lanes[j][col]=z[j]
      if not ok:continue
      blob=b''.join(lanes)
      if hashlib.sha256(blob).digest()==H[t]:found=blob;break
    if found is None:print('MISS',t,{st:len(l) for st,l in rows[t].items()});return None
    S[(t-bb)*ia%m]=found
  data=b''.join(S[k] for k in sorted(S))[:v['compressed_bytes']];out=zlib.decompress(data);print('inner ok',hashlib.sha256(out).hexdigest()==v['inner_sha256'],len(out),out[:16])
  return out
if __name__=='__main__':
  p=sys.argv[1];n=0
  while True:
    o=vol(p);n+=1
    if o is None:break
    p=f'/tmp/b/v{n}.sqlite';open(p,'wb').write(o)
    if not o.startswith(b'SQLite format'):print('END',o[:300]);break
    c=sqlite3.connect(f'file:{p}?mode=ro',uri=True);print('tables',[r[0] for r in c.execute("select name from sqlite_master")])
```

**[`bo2.py`](bo2.py)**: layer 2: the XOR-delta journal

```python
import sys;sys.path.insert(0,'/tmp/s')
import sqlite3,json,hashlib,zlib,itertools,collections
def jrn(path):
  c=sqlite3.connect(f'file:{path}?mode=ro',uri=True);v=json.loads(c.execute("select value from configuration").fetchone()[0]);m=v['modulus']
  AP=c.execute("select logical,physical from calibration").fetchall();b=(0,)
  for (s1,t1),(s2,t2) in itertools.combinations(AP,2):
    if (s1-s2)%m:
      a=(t1-t2)*pow(s1-s2,-1,m)%m;bb=(t1-a*s1)%m;b=max(b,(sum((a*s+bb-t)%m==0 for s,t in AP),a,bb))
  _,a,bb=b;ia=pow(a,-1,m);print('addr',b[0],len(AP))
  E={p:e for p,e in c.execute("select physical,expected from page_map")}
  J=collections.defaultdict(list)
  for p,r,par,res,pay,crc in c.execute("select * from journal"):
    if zlib.crc32(pay)==crc:J[p].append((r,par,res,pay))
  P={}
  for p,exp in E.items():
    pages={bytes(12):bytes(v['page_bytes'])}
    for r,par,res,pay in sorted(J[p]):
      if par in pages:
        pg=pay if r==0 else bytes(x^y for x,y in zip(pay,pages[par]))
        d=hashlib.sha256(pg).digest()[:12]
        if d==res:pages[d]=pg
    if exp not in pages:print('MISS',p);return
    P[(p-bb)*ia%m]=pages[exp]
  data=b''.join(P[k] for k in sorted(P))[:v['length']];o=zlib.decompress(data)
  print('ok',hashlib.sha256(o).hexdigest()==v['volume_sha256'],len(o),o[:20]);return o
o=jrn(sys.argv[1]);open(sys.argv[2],'wb').write(o)
```

**[`blocks/base.py`](blocks/base.py)**: shared code for the 32 damaged blocks

```python
import sqlite3,json,zlib,bz2,lzma,hashlib,itertools,collections,struct,random,sys
sys.path.insert(0,'/tmp/s')
from w_gf import mul,inv,gsolve
DB=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith('sqlite') else '/tmp/b/v2.sqlite'
c=sqlite3.connect(f'file:{DB}?mode=ro',uri=True)
CAT={o:(l,json.loads(cd)) for o,l,cd in c.execute("select * from catalog")}
def rows(o,all=False):
  R=c.execute("select slot,part,body,crc,aux from fragments where oid=? order by slot,part",(o,)).fetchall()
  return R if all else [r for r in R if zlib.crc32(r[2])==r[3]]
def valid(b):
  return len(b)>=192 and b[:4]==b'RBL7' and zlib.crc32(b[:188])==struct.unpack('>I',b[188:192])[0]
def bylabel(l):return next(o for o,(x,_) in CAT.items() if x==l)
```

**[`blocks/run.py`](blocks/run.py)**: runs all block solvers and keeps the valid ones

```python
from d import *
res={}
for o,(l,cd) in CAT.items():
  try:
    C=D[l](o,cd);ok=[x for x in C if valid(x)]
    print('OK ' if ok else 'BAD',l,len(C),(C[0][:24].hex() if C else None),len(C[0]) if C else 0)
    if ok:res[o]=ok[0]
  except Exception as e:print('ERR',l,repr(e)[:150])
import pickle;pickle.dump(res,open('/tmp/b/blocks.pkl','wb'));print(len(res))
```

**[`bip.py`](bip.py)**: opens the evidence record chain

```python
import sys;sys.path.insert(0,'/tmp/s')
from g import *
import sqlite3
BC=sqlite3.connect('file:/tmp/b/ev.sqlite?mode=ro',uri=True)
BA=collections.defaultdict(dict)
for s,p,t,pay,crc in BC.execute("select * from archive"):
  if zlib.crc32(pay)==crc:BA[s][p]=pay
def bent(n):return b''.join(BA[n][k] for k in sorted(BA[n]))
def plr(b):
  assert b[:4]==b'PLR4';hl,fc=struct.unpack('>II',b[4:12]);h=json.loads(b[12:12+hl]);i=12+hl;F={}
  for _ in range(fc):
    nl,sz=struct.unpack('>HI',b[i:i+6]);i+=6;nm=b[i:i+nl].decode();i+=nl;F[nm]=b[i:i+sz];i+=sz
  return h,F
def wop(n,prev):
  c=bent(n);k=hashlib.shake_256(b'BI'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
def plrs(b):
  R=[];i=0
  while i<len(b):
    if i==0:assert b[:4]==b'PLR4';i=4
    hl,fc=struct.unpack('>II',b[i:i+8]);h=json.loads(b[i+8:i+8+hl]);i+=8+hl;F={}
    for _ in range(fc):
      nl,sz=struct.unpack('>HI',b[i:i+6]);i+=6;nm=b[i:i+nl].decode();i+=nl;F[nm]=b[i:i+sz];i+=sz
    R.append((h,F))
  return R
```

**[`bi_1.py`](bi_1.py)**: representative record solver: Phase Mesh

```python
#Phase Mesh
import json,collections
def solve(j):
  p=j['modulus'];N=j['nodes'];a0,v0=j['anchor'];E=j['readings']
  adj=collections.defaultdict(list)
  for e in E:adj[e['a']].append((e['b'],e['delta']));adj[e['b']].append((e['a'],-e['delta']))
  ph={a0:v0}
  for b,d in adj[a0]:ph[b]=(v0+d)%p
  for _ in range(20):
    nw={a0:v0}
    for v in N:
      if v==a0:continue
      c=collections.Counter((ph[u]-d)%p for u,d in adj[v] if u in ph);nw[v]=c.most_common(1)[0][0]
    if nw==ph:break
    ph=nw
  bad=sorted(e['id'] for e in E if (ph[e['b']]-ph[e['a']])%p!=e['delta'])
  #print('faults',len(bad),j.get('faults'))
  return ','.join(str(ph[v]) for v in N)+'|'+','.join(bad)
```

Also in the scripts folder:

- [`blocks/d.py`](blocks/d.py): the 32 block solvers, one per damage model

> **Not saved:** the small step that XORs the 32 shares into the token and unseals the evidence database.

## Result

Both outer layers matched their stored hashes, all 32 blocks passed, the evidence hash matched, and the twentieth record opened to the flag.

## Flag

`BYPASS_CTF{c1nd3r5_c4nn07_8ury_7ru7h}`
