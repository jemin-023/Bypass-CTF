# Overlook Milepost

**Category:** OSINT · **Points:** 100

## Challenge Overview

> A Jackson scout found a marked trail map inside a lookout station beyond the highway. The patrol report contains measurements made from several landmarks, but some readings conflict with one another. The map may still reveal where the missing scouts stopped and what they recovered at those locations.

We are given a PNG map.

## Initial Insight

The picture is four 37×37 charts, and the patrol report is hidden in a PNG text chunk. The original file is needed, because re-saving the image removes that chunk.

## Approach (modular geometry, then chained decryption)

1. Each chart scrambles its coordinates with an affine map mod 37. Six landmark colours are enough to recover it.
2. For each scout stop there are six squared distances to the landmarks, and one is wrong. Exactly one grid cell agrees with five of the six.
3. Map that cell back to the picture and read its terrain colour.
4. Hash the 28 stops to get the first key, then open the 20 sealed notes.

## Key Derivation & Decryption

```
pixel     = A · (x, y) + e   (mod 37)
token     = SHA-256(compact JSON of the 28 [chart, x, y, terrain] entries)
key_n     = SHA-256(previous || salt)
keystream = HMAC-SHA256(key_n, u16be(n) || u32be(i))
note_n    = zlib.decompress(base64decode(body_n) XOR keystream)
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`om1.py`](om1.py)**: reads the charts and derives the first key

```python
import json,hashlib,itertools
from PIL import Image
J=json.load(open('/tmp/om/survey.json'));im=Image.open('/tmp/om/Overlook_Milepost.png').convert('RGB')
LP=[tuple(c) for c in J['landmark_palette']];LG=[tuple(c) for c in J['legend']];m=37
out=[]
for ch in J['charts']:
  k=ch['chart'];phys={}
  for X in range(m):
    for Y in range(m):
      c=im.getpixel((37*k+X,Y))
      if c in LP:phys.setdefault(LP.index(c),[]).append((X,Y))
  L=ch['landmark_coordinates']
  # solve affine: try all M,b
  sol=None
  for a,bb,c,d in itertools.product(range(m),repeat=4):
    if (a*d-bb*c)%m==0:continue
    x0,y0=L[0];X0,Y0=phys[0][0]
    e=(X0-a*x0-bb*y0)%m;f=(Y0-c*x0-d*y0)%m
    if all(((a*x+bb*y+e)%m,(c*x+d*y+f)%m) in phys.get(i,[]) for i,(x,y) in enumerate(L)):sol=(a,bb,c,d,e,f);break
  print(k,{i:v for i,v in phys.items()},sol)
  a,bb,c,d,e,f=sol
  for obs in ch['range_observations']:
    cands=[]
    for x in range(m):
      for y in range(m):
        if [x,y] in L:continue
        dd=[(x-u)**2+(y-v)**2 for u,v in L]
        if sum(p!=q for p,q in zip(dd,obs))==1:cands.append((x,y))
    assert len(cands)==1,(k,obs,cands)
    x,y=cands[0];P=((a*x+bb*y+e)%m,(c*x+d*y+f)%m);col=im.getpixel((37*k+P[0],P[1]))
    out.append([k,x,y,LG.index(col)])
s=json.dumps(out,separators=(',',':'));print(s);tok=hashlib.sha256(s.encode()).hexdigest();print(tok)
open('/tmp/om/token','w').write(tok)
```

**[`omn.py`](omn.py)**: note decryption

```python
import json,ast,hashlib,hmac,struct,zlib,base64
J=json.load(open('/tmp/om/survey.json'));N=J['notebook'];salt=bytes.fromhex(N['salt'])
PG=N['pages'] if isinstance(N['pages'],list) else ast.literal_eval(N['pages'])
PG={p['number']:p for p in PG}
def dec(n,prev):
  p=PG[n];ct=base64.b64decode(p['body']);key=hashlib.sha256(prev.encode()+salt).digest()
  ks=b''.join(hmac.new(key,struct.pack('>HI',n,i),'sha256').digest() for i in range(len(ct)//32+1))
  pt=zlib.decompress(bytes(a^b for a,b in zip(ct,ks)))
  h=p.get('sha256')
  if h and hashlib.sha256(pt).hexdigest()!=h:raise ValueError('sha')
  return pt
```

**[`om_trav.py`](om_trav.py)**: representative note solver: rotated direction walk

```python
#four direction symbols are rotated and possibly reflec
import itertools,hashlib
def solve(obs):
  o=obs[0]['json'];B=o['base'];H=len(B);W=len(B[0]);mv=o['moves'];ob=o['observations'];out=[]
  D=[(0,-1),(1,0),(0,1),(-1,0)]
  for rot in range(4):
    for ref in (0,1):
      dm=[]
      for s in range(4):
        k=((-s) if ref else s)+rot;dm.append(D[k%4])
      for sx in range(W):
        for sy in range(H):
          x,y=sx,sy;mis=int(B[y][x]!=ob[0]);ok=True
          for i,m in enumerate(mv):
            x+=dm[m][0];y+=dm[m][1]
            if not(0<=x<W and 0<=y<H):ok=False;break
            mis+=B[y][x]!=ob[i+1]
            if mis>7:ok=False;break
          if ok and mis==7:out.append(f'{sx},{sy}|{x},{y}')
  h=o.get('answer_sha256');good=[c for c in out if hashlib.sha256(c.encode()).hexdigest()==h]
  return good or out
```

**[`om_frames.py`](om_frames.py)**: representative note solver: local survey frames

```python
#Four local survey frames use independent integral invertible affine
import itertools,collections,math
from fractions import Fraction as F
def solve(obs):
  o=obs[0]['json'];C=collections.defaultdict(list)
  for r in o['calibration']:C[r[1]].append(r)
  A={};bad=[]
  for f,pts in C.items():
    best=None
    for p,q,r in itertools.combinations(pts,3):
      M=[[p[2],p[3],1],[q[2],q[3],1],[r[2],r[3],1]]
      det=M[0][0]*(M[1][1]-M[2][1])-M[0][1]*(M[1][0]-M[2][0])+(M[1][0]*M[2][1]-M[1][1]*M[2][0])
      if det==0:continue
      # solve for gx and gy coefficients via Cramer
      def sol(v):
        import numpy as np
        return [F(x).limit_denominator(1000) for x in np.linalg.solve(np.array(M,float),np.array(v,float))]
      cx=sol([p[4],q[4],r[4]]);cy=sol([p[5],q[5],r[5]])
      if any(c.denominator!=1 for c in cx+cy):continue
      cx=[int(c) for c in cx];cy=[int(c) for c in cy]
      inl=[t for t in pts if cx[0]*t[2]+cx[1]*t[3]+cx[2]==t[4] and cy[0]*t[2]+cy[1]*t[3]+cy[2]==t[5]]
      if best is None or len(inl)>len(best[0]):best=(inl,cx,cy)
      if len(best[0])>=13:break
    inl,cx,cy=best;A[f]=(cx,cy);bad+=[t[0] for t in pts if t not in inl]
  R=[]
  for rid,f,lx,ly,d in o['ranges']:
    cx,cy=A[f];R.append((rid,cx[0]*lx+cx[1]*ly+cx[2],cy[0]*lx+cy[1]*ly+cy[2],d))
  cnt=collections.Counter()
  for (i1,x1,y1,d1),(i2,x2,y2,d2) in itertools.combinations(R[:12],2):
    # integer points at sqrt(d1) from (x1,y1): enumerate
    r1=math.isqrt(d1)
    if r1*r1>d1+0: pass
    for dx in range(-r1,r1+1):
      dy2=d1-dx*dx;dy=math.isqrt(dy2)
      if dy*dy!=dy2:continue
      for s in ([dy,-dy] if dy else [0]):
        X,Y=x1+dx,y1+s
        if (X-x2)**2+(Y-y2)**2==d2:cnt[(X,Y)]+=1
  for P,_ in cnt.most_common(5):
    tr=[r[0] for r in R if (P[0]-r[1])**2+(P[1]-r[2])**2==r[3]]
    if len(tr)==24:
      return [f'{P[0]},{P[1]}|'+','.join(sorted(bad))+'|'+','.join(sorted(r[0] for r in R if r[0] not in tr))]
  return [str(cnt.most_common(5))]
```

Also in the scripts folder:

- [`omauto.py`](omauto.py): chain driver

> **Not saved:** the step that extracts the PNG text chunk into `survey.json`.

## Result

All 28 stops were unique, and the 20 notes opened in order. Six note types needed new solvers. The rest reused earlier ones. The last note is the flag.

## Flag

`BYPASS_CTF{7h3_r04d_83nd5_70w4rd_h0m3}`
