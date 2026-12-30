# Firefly Darkroom

**Category:** Forensics · **Points:** 150

## Challenge Overview

A BMP image with extra data appended after the pixels.

## Initial Insight

The trailer describes twelve pairs of 23×23 panels: a reference and a transformed "negative". Each pair lists anchor points, which is enough to undo the transform.

## Approach (image registration, then chained decryption)

1. For each panel, find which of the 8 rotations or reflections, plus a shift, maps the anchors.
2. Find the channel order and per-channel offsets.
3. Read the ±1 differences at the listed positions as bits. This gives a token.
4. The token unlocks a second BMP. Blue-channel differences between its two halves spell the dispatch key (CRC matched).
5. Open the 19 records that follow.

## Key Derivation & Decryption

```
key       = SHA-256(token as hex text)
keystream = HMAC-SHA256(key, nonce || u32be(i))
layer2    = zlib.decompress(ciphertext XOR keystream)
record_n  = zlib.decompress(entry_n XOR SHAKE256("SN" || u32be(n) || previous))
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`fd1.py`](fd1.py)**: panel alignment and token, opens the second bitmap

```python
import json,struct,numpy as np,itertools,hashlib,hmac,zlib
b=open('/tmp/fd/Firefly_Darkroom.bmp','rb').read()
off=struct.unpack('<I',b[10:14])[0];w,h=struct.unpack('<ii',b[18:26]);rs=(w*3+3)//4*4
img=np.zeros((abs(h),w,3),int)
for y in range(abs(h)):
  row=b[off+y*rs:off+y*rs+w*3];yy=abs(h)-1-y if h>0 else y
  img[yy]=np.frombuffer(row,np.uint8).reshape(w,3)[:,::-1]  # BGR->RGB
t=b[39798:];n=struct.unpack('<I',t[8:12])[0];J=json.loads(t[12:12+n]);ct=t[12+n:]
N=23;D=[lambda r,c:(r,c),lambda r,c:(c,N-1-r),lambda r,c:(N-1-r,N-1-c),lambda r,c:(N-1-c,r),lambda r,c:(r,N-1-c),lambda r,c:(N-1-r,c),lambda r,c:(c,r),lambda r,c:(N-1-c,N-1-r)]
bits='';
for P in J['panels']:
  k=P['panel'];ref=img[:,48*k:48*k+23];neg=img[:,48*k+25:48*k+48];A=P['anchors'];sol=None
  for di,f in enumerate(D):
    sh={((nr-f(r,c)[0])%N,(nc-f(r,c)[1])%N) for r,c,nr,nc in A}
    if len(sh)==1:sol=(di,sh.pop())
  di,(dr,dc)=sol;f=D[di]
  pos=lambda r,c:((f(r,c)[0]+dr)%N,(f(r,c)[1]+dc)%N)
  E=np.zeros((N,N,3),int);ch=None
  for perm in itertools.permutations(range(3)):
    os=[{(neg[pos(r,c)][perm[q]]-ref[r,c][q])%256 for r,c,_,_ in A} for q in range(3)]
    if all(len(o)==1 for o in os):ch=(perm,[o.pop() for o in os])
  perm,o=ch
  for r in range(N):
    for c in range(N):
      for q in range(3):E[r,c,q]=(neg[pos(r,c)][perm[q]]-o[q])%256
  for r,c in P['readout_positions']:
    d=(E[r,c,(r+c)%3]-ref[r,c,(r+c)%3]+128)%256-128;bits+='1' if d==1 else ('0' if d==-1 else '?')
print(bits.count('?'),len(bits))
tok=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).hex();print(tok)
a=J['archive'];key=hashlib.sha256(tok.encode()).digest();nn=bytes.fromhex(a['nonce']);st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,nn+struct.pack('>I',i),'sha256').digest();i+=1
o=zlib.decompress(bytes(x^y for x,y in zip(ct,st)));print(hashlib.sha256(o).hexdigest()==a['sha256'],len(o),o[:20])
open('/tmp/fd/l2.bmp','wb').write(o)
```

**[`fdp.py`](fdp.py)**: record decryption

```python
import struct,hashlib,zlib
_b=open('/tmp/fd/l2.bmp','rb').read();_t=_b[54+98304:];assert _t[:4]==b'BMF3'
_n=struct.unpack('>I',_t[4:8])[0];_i=8+_n;EN={};_k=1
while _i<len(_t):
  _m=struct.unpack('>I',_t[_i:_i+4])[0];EN[_k]=_t[_i+4:_i+4+_m];_i+=4+_m;_k+=1
def wop(n,prev):
  c=EN[n];k=hashlib.shake_256(b'SN'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
```

**[`cr_scan.py`](cr_scan.py)**: new puzzle type: shifted scanlines

```python
#Shifted Scanlines
def solve(o):
  j=o[0]['json'];A=j['alphabet'];out=''
  for tr in j['scans']:
    ref=tr[0];best=(-1,)
    for sc in tr[1:]:
      for k in range(len(A)):
        s=k+1;sh=ref[s:]+ref[:s];m=sum(a==b for a,b in zip(sh,sc))
        if m>best[0]:best=(m,k)
    out+=A[best[1]]
  return out
```

**[`cr_wm.py`](cr_wm.py)**: new puzzle type: three-plane watermark

```python
#Three-Plane Watermark
import base64
def solve(o):
  j=o[0]['json'];d=base64.b64decode(j['rgb']);W=j['width'];R=[]
  for sw in (0,1):
    bits=''
    for a,b in j['fiducials']:
      r,c=(a,b) if sw==0 else (b,a);i=(r*W+c)*3
      bits+=str((d[i]^d[i+1]^d[i+2])&1)
    R.append(bytes(int(bits[k:k+8],2) for k in range(0,len(bits),8)).decode('latin1'))
  return R
```

Also in the scripts folder:

- [`fdauto.py`](fdauto.py): chain driver

> **Not saved:** the step that reads the dispatch key from the second bitmap's blue channel.

## Result

The second bitmap's hash matched, the dispatch CRC matched, and all 19 records opened. The last one is the flag.

## Flag

`BYPASS_CTF{wh47_7h3_l19h7_l3f7_83h1nd}`
