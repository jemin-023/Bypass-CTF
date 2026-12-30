# Nocturne Relay

**Category:** Steganography · **Points:** 250

## Challenge Overview

> An abandoned radio station breaks years of silence. Its final transmission carries a message from someone long presumed dead.

We are given a WAV recording of that transmission. Flag format: `BYPASS_CTF{...}`.

## Initial Insight

The signal is not in what you hear. Subtracting the right channel from the left leaves clean DTMF (phone keypad) tones. The file also carries a large encrypted archive after the audio, in the low 4 bits of each 16-bit word, so the tones are only the way in.

## Approach (signal processing, error correction, chained decryption)

1. Take the side channel `(L - R) / 2` of the 16-bit stereo samples at 8 kHz.
2. Detect DTMF symbols with a 240-sample Hann window, hopping 40 samples. A long tone counts as the symbol twice.
3. The first 16 symbols are a hex pilot: their order maps each keypad symbol to a hex digit.
4. Split on the preamble `DABCA1`. Each packet has a 3-digit hex length followed by interleaved Hamming(7,4) code words.
5. Correct errors, keep packets that start with `NR` and pass their CRC32, and join the fragments to get the dispatch key.
6. Open the 61 encrypted layers in order.

## Key Derivation & Decryption

Layer `k` of the archive is opened with

```
keystream = SHAKE256("NR" || u32be(k) || previous)
plain     = zlib.decompress(cipher XOR keystream)
```

For layer 1, `previous` is the dispatch key. After that it is the previous layer's two puzzle answers joined by a line feed. A wrong answer makes decompression fail, so each layer checks the one before it. (The solver also had a fallback that joins all answers so far.)

Most puzzles state how many of their rows are corrupted, so we solved them by fitting on random minimal subsets and keeping the model that explains all but the stated faults.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`a.py`](a.py)**: pulls the hidden archive (`arc.bin`) out of the WAV

```python
import sys,struct,numpy as np
d=open(sys.argv[1],'rb').read()
a=np.frombuffer(d[308:308+1686780],'<i2').reshape(-1,2).astype(float)
print(a.shape,np.abs(a).max(0),np.abs(a[:,0]-a[:,1]).max())
n=np.frombuffer(d[1687602:],'<u2')&15
n=n.astype(np.uint8);b=bytes((n[0::2]<<4)|n[1::2]);open('/tmp/d/arc.bin','wb').write(b);print(len(b),struct.unpack('<I',b[:4]),b[:32].hex())
for nm,x in(('L',a[:,0]),('R',a[:,1])):
  e=np.array([np.sqrt((x[i:i+80]**2).mean()) for i in range(0,len(x),80)])
  print(nm,e[:150].astype(int).tolist(), e[::50].astype(int).tolist())
F=[697,770,852,941,1209,1336,1477,1633]
x=a.mean(1);W=240
for i in range(0,16000,120):
  s=x[i:i+W]*np.hanning(W);t=np.arange(W)/8000
  p=np.array([abs((s*np.exp(-2j*np.pi*f*t)).sum()) for f in F]);print(i,(p/1000).astype(int).tolist(),"123A456B789C*0#D"[p[:4].argmax()*4+p[4:].argmax()])
```

**[`c.py`](c.py)**: DTMF tone detection

```python
import sys,numpy as np
d=open(sys.argv[1],'rb').read()
a=np.frombuffer(d[308:308+1686780],'<i2').reshape(-1,2).astype(float)
F=[697,770,852,941,1209,1336,1477,1633];K="123A456B789C*0#D"
W=240;H=40;t=np.arange(W)/8000;E=np.exp(-2j*np.pi*np.outer(t,F))*np.hanning(W)[:,None]
e=np.array([a[i:i+80].std() for i in range(0,len(a),80)])
q=[i for i in range(len(e)) if e[i]<1300]
g=[];
for i in q:
  if g and i==g[-1][1]+1:g[-1][1]=i
  else:g.append([i,i])
print('quiet',[(x*80,(y+1)*80) for x,y in g if y-x>1][:80])
for nm,x in(('M',a.mean(1)),('S',(a[:,0]-a[:,1])/2)):
  st=np.arange(0,len(x)-W,H);X=np.lib.stride_tricks.sliding_window_view(x,W)[st];P=abs(X@E)
  s=[]
  for p in P:
    r=np.sort(p[:4]);c=np.sort(p[4:])
    s.append(K[p[:4].argmax()*4+p[4:].argmax()] if min(r[-1],c[-1])>5000 and r[-2]<.5*r[-1] and c[-2]<.5*c[-1] else '.')
  o=[];i=0
  while i<len(s):
    j=i
    while j<len(s) and s[j]==s[i]:j+=1
    o.append((s[i],i*H+W//2,j-i));i=j
  o=[z for z in o if z[0]!='.' and z[2]>2]
  print(nm,len(o),''.join(z[0] for z in o));print(o[:110])
```

**[`e.py`](e.py)**: tones to dispatch key (runs on top of `c.py`)

```python
import sys,re,zlib,struct
src=open('c.py').read().replace("print(","(lambda *a:None)(")
src=src.split("for nm,x in")[0]+"R={}\nfor nm,x in"+src.split("for nm,x in")[1].replace("(lambda *a:None)(nm,len(o)","R[nm]=o;(lambda *a:None)(nm,len(o)")
exec(src)
o=R['S'];s=''.join(z[0]*(2 if z[2]>20 else 1) for z in o)
mp={c:i for i,c in enumerate(s[:16])};h=''.join('%X'%mp[c] for c in s)
print(len(h));P=re.split('DABCA1',h[16:]);
out={}
for p in P[1:]:
  n=''.join(f'{int(c,16):04b}' for c in p[3:]);print(p[:3],len(p)-3)
  for L in(int(p[:3],16),):
    N=2*L*7
    if len(n)<N:continue
    b=n[:N];w=[b[i::2*L] for i in range(2*L)]
    w2=[b[i*7:i*7+7] for i in range(2*L)]
    for ww in(w,w2):
     v=''
     for c in ww:
      c=[int(z) for z in c];y=0
      for i in range(7):
        if c[i]:y^=i+1
      if y:c[y-1]^=1
      v+='%X'%(c[2]*8+c[4]*4+c[5]*2+c[6])
     r=bytes.fromhex(v)
     if r[:2]==b'NR':
       ok=zlib.crc32(r[:-4])==struct.unpack('>I',r[-4:])[0];print(L,r,ok);out.setdefault(r[2],[]).append(r[9:9+r[8]])
import itertools
C=[b"".join(c) for c in itertools.product(*[out[k] for k in sorted(out)])]
z=[c for c in C if zlib.crc32(c)==0x3ce58395][0]
z=zlib.decompress(z);print(z);open('/tmp/d/dispatch','wb').write(z)
b=open('/tmp/d/arc.bin','rb').read();n=struct.unpack('<I',b[:4])[0];print(n);j=0;i=0;L=[]
while i+4<=len(b):
  n=struct.unpack('<I',b[i:i+4])[0]
  if n==0 or i+4+n>len(b):print('stop',i,n);break
  L.append(n);i+=4+n
print(len(L),L,i,len(b))
```

**[`k.py`](k.py)**: opens one layer

```python
import hashlib,zlib,struct,json,os
b=open('/tmp/d/arc.bin','rb').read();R=[];i=0
while i<len(b):
  n=struct.unpack('<I',b[i:i+4])[0];R.append(b[i+4:i+4+n]);i+=4+n
def op(seq,prev):
  c=R[seq-1];k=hashlib.shake_256(b'NR'+struct.pack('>I',seq)+prev.encode()).digest(len(c))
  p=zlib.decompress(bytes(x^y for x,y in zip(c,k)))
  if p[:4]!=b'NRC4':return p
  o=[];i=4
  while i<len(p):
    n=struct.unpack('<I',p[i:i+4])[0];o.append(json.loads(p[i+4:i+4+n]));i+=4+n
  return o
```

**[`s1.py`](s1.py)**: solver for layer 1 (parity grid and stream cipher)

```python
from g import *
o=L(1);j=o[0][0]['json'];print({k:v for k,v in j.items() if k not in('known','parities')})
kn={int(k):v for k,v in j['known'].items()};N=169
rows=[]
for p in j['parities']:
  m=0;r=p['parity']
  for c in p['cells']:
    if c in kn:r^=kn[c]
    else:m^=1<<c
  rows.append(m|r<<N)
piv={}
for r in rows:
  for c,q in piv.items():
    if r>>c&1:r^=q
  if r&((1<<N)-1):
    c=(r&-r).bit_length()-1
    for d in piv:
      if piv[d]>>c&1:piv[d]^=r
    piv[c]=r
print(len(piv))
for c,q in piv.items():kn[c]=q>>N
a1=''.join(str(kn[i]) for i in range(N));print(zlib.crc32(a1.encode()),hex(zlib.crc32(a1.encode())))
j=o[1][0]['json'];p=257
def run(a,b,S,xs):
  for x in xs:
    y=(a*x+b+S)%p;S=(3*S+5*x+y)%p;yield y
for a in range(1,p):
  xs,ys=j['probes'][0];c=(ys[0]-a*xs[0])%p;d=(ys[1]-a*xs[1]-5*xs[0]-ys[0])%p
  S=(d-c)*pow(2,-1,p)%p;b=(c-S)%p
  if all(list(run(a,b,S,x))==y for x,y in j['probes']):
    r=[]
    for y in j['target']:
      x=(y-b-S)*pow(a,-1,p)%p;r.append(x);S=(3*S+5*x+y)%p
    a2=bytes(r).decode();print(a,b,a2,hashlib.sha256(a2.encode()).hexdigest()==j['answer_sha256'])
save(1,[a1,a2])
```

Also in the scripts folder:

- [`g.py`](g.py): shared library, including the robust modular solver
- [`r1.py`](r1.py): opens layer 1
- [`auto.py`](auto.py): reuses earlier solvers on repeated puzzle types

## Puzzle Types

| Puzzle family | How we solved it |
|---|---|
| Noisy affine and polynomial fits | robust subset fitting |
| Coded data stripes | decode, then check the stated CRC or hash |
| Constraint puzzles | constraint search |
| Scheduling | exact search |
| Sequence alignment | dynamic programming |

## Result

All 61 layers decrypted cleanly. The last layer is the flag.

## Flag

`BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}`
