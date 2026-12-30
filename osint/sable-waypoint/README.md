# Sable Waypoint

**Category:** OSINT · **Points:** 200

## Challenge Overview

A single PNG of a survey atlas: a 96×96 grid of coloured cells with a character in each, six 11×11 plates (A to F) with numbered markers, and a table of squared distances between plates marked "1 bad".

## Initial Insight

This has the same layout as Aster Meridian. The visible map only gives a key. The real challenge is hidden in custom chunks of the PNG. Re-saving the image strips those chunks, so the original file must be kept byte for byte (zip it when sharing).

## Approach (pattern matching, then chained decryption)

1. Read every cell's colour and base32 letter.
2. Match each plate against the grid under all 8 rotations and reflections. Each plate matches three places.
3. Use the distance table to choose: only one placement fits 14 of the 15 distances, and the wrong entry is the pair A-F.
4. Read the letters under markers 01 to 16, plate A to F, and base32-decode them.

## Key Derivation & Decryption

```
dispatch  = DISPATCH-5F3100691AD21B69D9C9035F8BB05A2953848C23088A9C43
keystream = SHAKE256("SW" || u32be(k) || previous)
plain     = zlib.decompress(chunk_k XOR keystream)
```

The records are the PNG's `aSTr` chunks, each `u32be sequence || ciphertext`. There are 55.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`ex.py`](ex.py)**: reads the 96×96 grid

```python
from PIL import Image;import numpy as np,collections,pickle
a=np.array(Image.open('i.png').convert('RGB')).astype(int)
PAL={(171,165,190):'P',(218,201,160):'Y',(155,188,167):'G',(189,199,220):'B',(180,202,172):'L',(158,190,200):'C',(218,175,155):'R'}
dark=(np.abs(a-[22,35,40]).sum(2)<60)
def cc(block):
  c=collections.Counter(map(tuple,block.reshape(-1,3)));
  for k,_ in c.most_common():
    if k in PAL:return PAL[k]
G=[[None]*96 for _ in range(96)];GL={}
for r in range(96):
  for c in range(96):
    y,x=90+10*r,35+10*c;G[r][c]=cc(a[y:y+10,x:x+10])
    GL[(r,c)]=dark[y:y+10,x:x+10].astype(np.uint8).tobytes()
cl=collections.Counter(GL.values());print(len(cl))
pickle.dump((G,GL),open('g.pkl','wb'))
for k,n in cl.most_common(50):
  m=np.frombuffer(k,np.uint8).reshape(10,10);print(n);print('\n'.join(''.join('#' if v else '.' for v in row) for row in m))
```

**[`pl.py`](pl.py)**: reads the six plates and their markers

```python
from PIL import Image;import numpy as np,collections,pickle
a=np.array(Image.open('i.png').convert('RGB')).astype(int)
PAL={(171,165,190):'P',(218,201,160):'Y',(155,188,167):'G',(189,199,220):'B',(180,202,172):'L',(158,190,200):'C',(218,175,155):'R'}
X0={'A':1020,'B':1308,'C':1596,'D':1020,'E':1308,'F':1596};Y0={'A':112,'B':112,'C':112,'D':438,'E':438,'F':438}
s=25;white=(np.abs(a-[251,248,235]).sum(2)<8)
P={}
for p in 'ABCDEF':
  g=[];mk=[]
  for r in range(11):
    row=''
    for c in range(11):
      y0,x0=int(Y0[p]+r*s),int(X0[p]+c*s);blk=a[y0+2:int(Y0[p]+(r+1)*s)-1,x0+2:int(X0[p]+(c+1)*s)-1]
      cn=collections.Counter(map(tuple,blk.reshape(-1,3)));row+=next((PAL[k] for k,_ in cn.most_common() if k in PAL),'?')
    g.append(row)
  # white boxes
  W=white[Y0[p]:Y0[p]+275,X0[p]:X0[p]+275]
  from scipy import ndimage
  lab,n=ndimage.label(W)
  for i,sl in enumerate(ndimage.find_objects(lab)):
    ys,xs=sl;cy=(ys.start+ys.stop)/2;cx=(xs.start+xs.stop)/2
    dg=(np.abs(a[Y0[p]+ys.start:Y0[p]+ys.stop,X0[p]+xs.start:X0[p]+xs.stop]-[22,35,40]).sum(2)<80)
    mk.append((int(cy//s),int(cx//s),(ys.stop-ys.start,xs.stop-xs.start),dg))
  P[p]=(g,mk);print(p);print('\n'.join(g));print([(m[0],m[1],m[2]) for m in mk])
pickle.dump(P,open('p.pkl','wb'))
```

**[`m.py`](m.py)**: reads the marker numbers

```python
import pickle,numpy as np
from PIL import Image
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
LAB=dict(zip(range(10),'0829151643'.replace('','')[:0] or ['0','8','2','9','1','5','6','4','3','7']))
glyphs=[]
for p,(g,mk) in P.items():
  for r,c,sz,dg in mk:
    if sz!=(10,14):continue
    cols=np.where(dg.any(0))[0];gaps=[x for x in range(cols.min(),cols.max()) if not dg[:,x].any()]
    for h in (dg[:,cols.min():gaps[0]],dg[:,gaps[-1]+1:cols.max()+1]):
      k=h.tobytes()+bytes(h.shape)
      if k not in glyphs:glyphs.append(k)
M={}
for p,(g,mk) in P.items():
  L=[]
  for r,c,sz,dg in mk:
    if sz!=(10,14):continue
    cols=np.where(dg.any(0))[0];gaps=[x for x in range(cols.min(),cols.max()) if not dg[:,x].any()]
    n=''.join(LAB[glyphs.index(h.tobytes()+bytes(h.shape))] for h in (dg[:,cols.min():gaps[0]],dg[:,gaps[-1]+1:cols.max()+1]))
    L.append((int(n),r,c))
  M[p]=sorted(L);print(p,M[p])
pickle.dump(M,open('m.pkl','wb'))
```

**[`match.py`](match.py)**: matches plates against the grid

```python
import pickle,numpy as np
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
CS='PYGBLCR';A=np.array([[CS.index(x) for x in r] for r in G])
OH=np.stack([(A==k) for k in range(7)]).astype(np.int32)  # 7x96x96
def vars_(g):
  g=np.array([[CS.index(x) for x in r] for r in g]);return {'id':g,'r90':np.rot90(g),'r180':np.rot90(g,2),'r270':np.rot90(g,3),'fh':g[:,::-1],'fv':g[::-1],'t':g.T,'at':np.rot90(g,2).T}
out={}
for p,(g,mk) in P.items():
  res=[]
  for nm,v in vars_(g).items():
    for r in range(81):
      for c in range(81):
        W=OH[:,r:r+16,c:c+16]
        C=np.array([[W[a][v==k].sum() for a in range(7)] for k in range(7)])
        res.append((int(C.max(1).sum()),int(np.trace(C)),nm,r,c))
  res.sort(reverse=True);out[p]=res[:10];print(p,res[:6])
pickle.dump(out,open('match.pkl','wb'))
```

**[`match2.py`](match2.py)**: matches plates at wider sampling steps

```python
import pickle,numpy as np
P=pickle.load(open('p.pkl','rb'));G,GL=pickle.load(open('g.pkl','rb'))
CS='PYGBLCR';A=np.array([[CS.index(x) for x in r] for r in G])
def vars_(g):
  g=np.array([[CS.index(x) for x in r] for r in g]);return {'id':g,'r90':np.rot90(g),'r180':np.rot90(g,2),'r270':np.rot90(g,3),'fh':g[:,::-1],'fv':g[::-1],'t':g.T,'at':np.rot90(g,2).T}
for p,(g,mk) in P.items():
  res=[]
  for nm,v in vars_(g).items():
    for s in range(2,7):
      for r in range(96-15*s):
        for c in range(96-15*s):
          W=A[r:r+15*s+1:s,c:c+15*s+1:s];res.append(((W==v).sum(),nm,s,r,c))
  res.sort(reverse=True);print(p,res[:4])
```

**[`swp.py`](swp.py)**: record decryption

```python
import struct,hashlib,zlib
_b=open('/tmp/swz/Sable_Waypoint.png','rb').read();EN={};_i=8
while _i<len(_b):
  _n=struct.unpack('>I',_b[_i:_i+4])[0];_t=_b[_i+4:_i+8]
  if _t==b'aSTr':d=_b[_i+8:_i+8+_n];EN[struct.unpack('>I',d[:4])[0]]=d[4:]
  _i+=12+_n
def wop(n,prev):
  c=EN[n];k=hashlib.shake_256(b'SW'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
```

Also in the scripts folder:

- [`swauto.py`](swauto.py): chain driver

> **Not saved:** the step that uses the distance table to place the plates and decodes the letters into the dispatch key.

## Result

All 55 records are solved, mostly with solvers from earlier challenges. Three puzzle types were new. The last record holds the flag.

## Flag

`BYPASS_CTF{sable_waypoint_8b7d50e9025cd3bed12be7d41c92d9e6}`
