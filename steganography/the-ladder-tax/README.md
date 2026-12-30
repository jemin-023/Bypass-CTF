# The Ladder Tax

**Category:** Steganography · **Points:** 150

## Challenge Overview

An animated PNG with 129 frames.

## Initial Insight

The frames change small patches by tiny amounts, the frame delays act as labels, and even the scanline filter bytes carry data. There are three separate layers, one inside the next.

## Approach (mathematical: finite Radon transform, path search, lattice)

1. **Exposures.** Eight frames add ±noise to red and blue. Trying the eight sign combinations gives clean binary planes. One is a written instruction page. XORing two groups of four planes gives two shards of a JSON control file, each with a matching hash.
2. **Hidden grid.** 120 small frames are projections of a 43×43 grid mod 43 (3 copies per view, 4 views missing), with shuffled slope labels. 250 anchor cells hidden in the scanline filter bytes let us assign the slopes and solve the missing views.
3. **Route.** A constrained cheapest path across the grid gives the key to the next seal.
4. **Lattice.** That seal hides six numbers behind truncated measurements. Lattice reduction recovers them.

## Key Derivation & Decryption

**Projections and inverse.** For slope `s`, `P_s[i]` is the sum of the grid along the line `x + s·y = i (mod 43)`, and `P_y` is the row sums. With `T = 58551` the grid total:

```
M[y][x] = ( Σ_s P_s[(x + s·y) mod 43] + P_y[y] − T ) / 43
```

**Route rules.** Start top-left, end bottom-right. Moves are right or down by 1, plus a ladder jump of 3 right (if bit 16 of the cell is set) or down (bit 32). Entering a cell costs `v mod 16` (+4 by ladder), with tie cost `((131r + 197c + 53v) XOR ((r+1)(c+1))) mod 997`. The route must use exactly 4 right and 6 down ladders, make 22 turns and end with a stamp checksum of 5.

```
key1      = SHA-256(compact JSON of the path)
keystream = HMAC-SHA256(key1, u32be(i))
```

**Lattice.** With `p = 2^61 − 1`, there are 36 leaks `Q_i = (<T_i, z> mod p) >> 37`, two of them faked. The `T_i` come from the path cells. The second key is SHA-256 of the compact JSON of `z`, used the same way.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

Run in order, `lt1.py` to `lt9.py`.

**[`lt1.py`](lt1.py)**: anchor cells from the filter bytes

```python
import struct,zlib,numpy as np,collections,pickle
b=open('/tmp/lt/The_Ladder_Tax.png','rb').read();i=8;fr=[];cur=None;idat=b''
while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0];t=b[i+4:i+8];d=b[i+8:i+8+n]
  if t==b'fcTL':cur=dict(zip('seq w h x y dn dd dp bl'.split(),struct.unpack('>IIIIIHHBB',d[:26])));cur['data']=b'';fr.append(cur)
  elif t==b'IDAT':fr[-1]['data']+=d
  elif t==b'fdAT':fr[-1]['data']+=d[4:]
  i+=12+n
for f in fr:
  raw=zlib.decompress(f['data']);st=f['w']*3+1;f['filt']=[raw[k*st] for k in range(f['h'])];f['raw']=raw
pickle.dump(fr,open('/tmp/lt/fr.pkl','wb'))
base=''.join(map(str,fr[0]['filt']))
big=sorted(fr[1:9],key=lambda f:f['dn'])
dig=base+''.join(''.join(map(str,f['filt'])) for f in big)
print(len(dig),set(dig))
cnt=int(dig[:4],5);print('anchors',cnt)
A=[]
for k in range(cnt):
  v=int(dig[4+8*k:12+8*k],5);A.append((v//64//43,v//64%43,v%64))
print(A)
pickle.dump(A,open('/tmp/lt/anch.pkl','wb'))
```

**[`lt2.py`](lt2.py)**: projections from the 120 frames

```python
import numpy as np,pickle,collections
from PIL import Image
fr=pickle.load(open('/tmp/lt/fr.pkl','rb'))
f0=np.array(Image.open('/tmp/lt/fr/000.png')).astype(int)
V=collections.defaultdict(list)
for k in range(9,129):
  a=np.array(Image.open(f'/tmp/lt/fr/{k:03d}.png')).astype(int)
  d=(a-f0)[128:392,64:136,0]
  m=d.reshape(44,6,12,6).sum((1,3))
  bits=(m>0).astype(int)
  if k==9:print(m[:3])
  a6=int(''.join(map(str,bits[0,:6])),2);b6=int(''.join(map(str,bits[0,6:])),2)
  rows=[int(''.join(map(str,bits[r])),2) for r in range(1,44)]
  bins=[None]*43
  for j in range(43):bins[(a6*j+b6)%43]=rows[j]
  V[fr[k]['dn']].append(bins)
print(sorted((k,len(v)) for k,v in V.items()))
pickle.dump(dict(V),open('/tmp/lt/V.pkl','wb'))
```

**[`lt3.py`](lt3.py)**: fits the slope labels of the clean views

```python
import pickle,collections,itertools
V=pickle.load(open('/tmp/lt/V.pkl','rb'));p=43
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
amb={k:[i for i,c in enumerate(v) if len(c)>1] for k,v in C.items()}
print({k:a for k,a in amb.items() if a})
fix=lambda c:[x[0] for x in c]
T={k:sum(fix(C[k])) for k in list(range(1,8))+[44]};print(T)
Tt=T[1]
mom=lambda P,k:sum(P[v]*pow(v,k,p) for v in range(43))%p
P0=fix(C[1]);Py=fix(C[44]);X1=mom(P0,1);Y1=mom(Py,1);X2=mom(P0,2);Y2=mom(Py,2)
P1=fix(C[2]);XY=(mom(P1,2)-X2-Y2)*pow(2,-1,p)%p
for s in range(7):print(s,mom(fix(C[s+1]),1)==(X1+s*Y1)%p,mom(fix(C[s+1]),2)==(X2+2*s*XY+s*s*Y2)%p)
R={}
for k,c in C.items():
  if k<=7 or k==44:R[k]=(k-1 if k<=7 else 'y',fix(c));continue
  sol=[]
  for comb in itertools.product(*c):
    if sum(comb)!=Tt:continue
    for s in range(7,43):
      if mom(comb,1)==(X1+s*Y1)%p and mom(comb,2)==(X2+2*s*XY+s*s*Y2)%p:sol.append((s,comb))
  R[k]=sol
  if len(sol)!=1:print('label',k,len(sol),[x[0] for x in sol])
  else:R[k]=sol[0]
pickle.dump(R,open('/tmp/lt/R.pkl','wb'))
print(sorted(R[k][0] for k in R if isinstance(R[k],tuple) and R[k][0]!='y'))
```

**[`lt4.py`](lt4.py)**: assigns the shuffled slopes

```python
import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()};T=58551
P={k:np.array([np.mean(c) for c in v]) for k,v in C.items()}
ay=np.array([a[0] for a in A]);ax=np.array([a[1] for a in A]);am=np.array([a[2] for a in A])
R=43*am+T-P[44][ay]-sum(P[s+1][(ax+s*ay)%p] for s in range(7))
R=R-R.mean()
labels=[k for k in P if 8<=k<=43];assign={}
res=R.copy()
for it in range(32):
  best=None
  for L in labels:
    if L in assign:continue
    sc=[]
    for s in range(7,43):
      if s in assign.values():sc.append(np.nan);continue
      f=P[L][(ax+s*ay)%p];f=f-f.mean();sc.append((res@f)/np.sqrt(f@f))
    sc=np.array(sc);sc2=np.where(np.isnan(sc),-1e18,sc);o=np.argsort(sc2)[::-1];marg=sc2[o[0]]-sc2[o[1]] if len(o)>1 else 0
    z=(sc2[o[0]]-np.nanmean(sc))/(np.nanstd(sc)+1e-9)
    if best is None or z>best[0]:best=(z,L,o[0]+7,marg)
  z,L,s,m=best;assign[L]=s;f=P[L][(ax+s*ay)%p];res=res-(f-f.mean())
  print(it,L,s,round(z,2),round(m,1),round(res.std(),1))
pickle.dump(assign,open('/tmp/lt/assign.pkl','wb'))
```

**[`lt5.py`](lt5.py)**: solves the missing views

```python
import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43;T=58551
asg=pickle.load(open('/tmp/lt/assign.pkl','rb'))
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
S={s:k for k,s in asg.items()};S.update({s:s+1 for s in range(7)})
miss=[s for s in range(43) if s not in S];print('missing',miss)
amb=[(k,i) for k in C for i in range(43) if len(C[k][i])>1]
base={k:np.array([c[0] if len(c)==1 else 0 for c in C[k]],float) for k in C}
ncol=43*len(miss)+len(amb);rows=[];rhs=[]
for y,x,m in A:
  r=np.zeros(ncol);val=43*m+T-base[44][y]
  for s,k in S.items():
    v=(x+s*y)%p;val-=base[k][v]
    if (k,v) in amb:r[43*len(miss)+amb.index((k,v))]+=1
  if (44,y) in amb:r[43*len(miss)+amb.index((44,y))]+=1
  for j,s in enumerate(miss):r[43*j+(x+s*y)%p]+=1
  rows.append(r);rhs.append(val)
M=np.array(rows);b=np.array(rhs)
# total constraints for missing views
for j in range(len(miss)):
  r=np.zeros(ncol);r[43*j:43*j+43]=1;rows.append(r);rhs.append(T)
M=np.array(rows);b=np.array(rhs)
sol,res,rk,_=np.linalg.lstsq(M,b,rcond=None);print('rank',rk,ncol,'resid',np.abs(M@sol-b).max())
d=sol[43*len(miss):]
for (k,i),v in zip(amb,d):
  if min(abs(v-c) for c in C[k][i])>0.5:print('amb off',k,i,v,C[k][i])
pickle.dump((S,miss,amb,sol),open('/tmp/lt/sol.pkl','wb'))
```

**[`lt6.py`](lt6.py)**: rebuilds the 43×43 grid

```python
import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43;T=58551
S,miss,amb,sol=pickle.load(open('/tmp/lt/sol.pkl','rb'))
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
d=sol[43*len(miss):];P={}
for k in C:P[k]=[c[0] for c in C[k]]
for (k,i),v in zip(amb,d):P[k][i]=min(C[k][i],key=lambda c:abs(c-v))
W={s:sol[43*j:43*j+43] for j,s in enumerate(miss)}
print({s:np.abs(w-np.round(w)).max() for s,w in W.items()})
M=np.zeros((43,43))
for y in range(43):
  for x in range(43):
    t=sum(P[k][(x+s*y)%p] for s,k in S.items())+sum(W[s][(x+s*y)%p] for s in miss)+P[44][y]-T
    M[y,x]=t/43
print(np.abs(M-np.round(M)).max(),M.min(),M.max())
M=np.round(M).astype(int);print(all(M[y,x]==m for y,x,m in A))
pickle.dump(M,open('/tmp/lt/M.pkl','wb'))
```

**[`lt7.py`](lt7.py)**: route dynamic program

```python
import pickle,numpy as np,json,hashlib,hmac,struct
M=pickle.load(open('/tmp/lt/M.pkl','rb'));N=43;BIG=100000;INF=np.int32(2**31-1)
def cost(r,c,lad):
  v=int(M[r,c]);pr=v%16+(4 if lad else 0);se=((131*r+197*c+53*v)^((r+1)*(c+1)))%997;st=(((r+1)*(c+1))^v)%11
  return pr*BIG+se,st
D=np.full((N,N,5,7,3,23,11),INF,dtype=np.int32);D[0,0,0,0,2,0,0]=0
for r in range(N):
  for c in range(N):
    cur=D[r,c]
    if (cur==INF).all():continue
    v=int(M[r,c])
    moves=[(0,1,0,0),(1,0,1,0)]
    if v&16:moves.append((0,3,0,1))
    if v&32:moves.append((3,0,1,1))
    for dr,dc,dr_,lad in moves:
      nr,nc=r+dr,c+dc
      if nr>=N or nc>=N:continue
      cs,st=cost(nr,nc,lad)
      src=cur
      if lad:
        if dr_==0:src=np.concatenate([np.full((1,7,3,23,11),INF,np.int32),cur[:4]],0)  # lr+1
        else:src=np.concatenate([np.full((5,1,3,23,11),INF,np.int32),cur[:,:6]],1)
      # direction change
      d=dr_;new=np.full((5,7,3,23,11),INF,np.int32)
      for pd in range(3):
        s=src[:,:,pd]
        if pd==2 or pd==d:sh=s
        else:sh=np.concatenate([np.full((5,7,1,11),INF,np.int32),s[:,:,:22]],2)
        sh=np.roll(sh,st,axis=3)
        cand=np.where(sh==INF,INF,sh+np.int32(cs))
        new[:,:,d]=np.minimum(new[:,:,d],cand)
      D[nr,nc]=np.minimum(D[nr,nc],new)
best=D[N-1,N-1,4,6,:2,22,5];print(best,best.min()//BIG,best.min()%BIG)
pickle.dump(None,open('/tmp/lt/dummy','wb'))
np.save('/tmp/lt/D.npy',D)
```

**[`lt8.py`](lt8.py)**: traces the route and opens the next seal

```python
import pickle,numpy as np,json,hashlib,hmac,struct
M=pickle.load(open('/tmp/lt/M.pkl','rb'));D=np.load('/tmp/lt/D.npy');N=43;BIG=100000;INF=2**31-1
def cost(r,c,lad):
  v=int(M[r,c]);return (v%16+(4 if lad else 0))*BIG+((131*r+197*c+53*v)^((r+1)*(c+1)))%997,(((r+1)*(c+1))^v)%11
d=int(np.argmin(D[42,42,4,6,:2,22,5]));state=(42,42,4,6,d,22,5);path=[(42,42,0)];
val=int(D[state])
while state[:2]!=(0,0):
  r,c,lr,ld,d,ch,st=state;found=None
  for dr,dc,lad in [(0,1,0),(1,0,0),(0,3,1),(3,0,1)]:
    pr,pc=r-dr,c-dc
    if pr<0 or pc<0:continue
    md=0 if dc else 1
    if md!=d:continue
    if lad and not (int(M[pr,pc])&(16 if dc else 32)):continue
    cs,s=cost(r,c,lad);plr=lr-(lad and dc>0);pld=ld-(lad and dr>0)
    if plr<0 or pld<0:continue
    for pd in range(3):
      pch=ch-(0 if pd in(2,d) else 1)
      if pch<0:continue
      ps=(st-s)%11;cand=(pr,pc,plr,pld,pd,pch,ps)
      if D[cand]!=INF and D[cand]+cs==val:found=(cand,lad);break
    if found:break
  state,lad=found;path[-1]=(r,c,lad);val=int(D[state]);path.append((state[0],state[1],0))
path=path[::-1];path[0]=(0,0,0)
mat=json.dumps([list(x) for x in path],separators=(',',':'));print(len(path),mat[:200])
j=json.load(open('/tmp/lt/ldr.json'));ct=bytes.fromhex(j['sealed']['ciphertext'])
key=hashlib.sha256(mat.encode()).digest();st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,struct.pack('>I',i),'sha256').digest();i+=1
pt=bytes(a^b for a,b in zip(ct,st));print(pt,hashlib.sha256(pt).hexdigest()==j['sealed']['sha256'])
```

**[`lt9.py`](lt9.py)**: lattice attack and flag

```python
import json,hashlib,hmac,struct,random,sys
sys.path.insert(0,'/tmp/s')
from fpylll import IntegerMatrix,LLL,BKZ
exec(open('lt8.py').read().split("j=json.load")[0].replace("print(len(path),mat[:200])",""))
j=json.load(open('/tmp/lt/ldr.json'));ct=bytes.fromhex(j['sealed']['ciphertext'])
key=hashlib.sha256(mat.encode()).digest();st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,struct.pack('>I',i),'sha256').digest();i+=1
R=json.loads(bytes(a^b for a,b in zip(ct,st)))
p=2**61-1;Q=R['observed'];P=[list(x) for x in path]
def tt(i,cell,jj):
  return 1+int.from_bytes(hashlib.sha256(json.dumps([i,cell,jj],separators=(',',':')).encode()).digest()[:8],'big')%(p-1)
T=[[tt(i,P[i],jj) for jj in range(6)] for i in range(1,37)]
def ok(z):return sum(((sum(t*x for t,x in zip(T[i],z))%p)>>37)==Q[i] for i in range(36))
def attempt(idx):
  n=len(idx);S=2**24;dim=n+7;B=IntegerMatrix(dim,dim)
  for a,i in enumerate(idx):B[a,a]=p*S
  for jj in range(6):
    for a,i in enumerate(idx):B[n+jj,a]=T[i][jj]*S
    B[n+jj,n+jj]=1
  for a,i in enumerate(idx):B[n+6,a]=-(Q[i]*2**37+2**36)*S
  B[n+6,n+6]=2**61
  LLL.reduction(B);BKZ.reduction(B,BKZ.Param(20))
  for r in range(dim):
    row=[B[r,k] for k in range(dim)]
    if abs(row[-1])==2**61:
      sg=1 if row[-1]>0 else -1;z=[(sg*row[n+jj])%p for jj in range(6)]
      return z
random.seed(1)
for it in range(200):
  idx=random.sample(range(36),24);z=attempt(idx)
  if z and ok(z)>=34:print(it,z,ok(z));break
mat2=json.dumps(z,separators=(',',':'));ct=bytes.fromhex(R['sealed']['ciphertext'])
key=hashlib.sha256(mat2.encode()).digest();st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,struct.pack('>I',i),'sha256').digest();i+=1
pt=bytes(a^b for a,b in zip(ct,st));print(pt,hashlib.sha256(pt).hexdigest()==R['sealed']['sha256'])
```

> **Not saved:** the first layer (combining the eight exposure frames into the instruction page and control file `ldr.json`) and the export of the frames to PNG files.

## Result

The rebuilt grid matched all 250 anchors, the route unsealed the next layer with a matching hash, and the recovered six numbers decrypted the flag with a matching hash.

## Flag

`BYPASS_CTF{gr4v17y_h45_n0_jur15d1c710n}`
