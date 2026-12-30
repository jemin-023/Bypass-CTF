# The Drawer Ledger — Writeup

**Category:** Steganography / Misc (multi-layer puzzle chain)
**Flag:** `BYPASS_CTF{l457_5p00n_54v3d_c1v1l1z4710n}`

> Challenge file: `stero/The_Drawer_Ledger.png` (2304x2304, 8-bit palette PNG, 1.5 MB).

## 1. Initial Insight

The picture is a harmless-looking comic ("THE WORLD HAS ENDED / BUT THIS DRAWER MIGHT HAVE LOOT": a survivor
holding up a spoon in a ruined office full of filing-cabinet drawers). The data is not in the file structure and not in the visible pixels.

1. **Container triage found nothing.** `file`, `exiftool`, `strings`, a hand-written PNG chunk walker (every CRC valid)
   showed exactly `IHDR, PLTE, 1xIDAT, IEND`, zero trailing bytes, no text chunks. So no metadata / appended-data stego.
2. **The palette is the tell.** The image is `mode P` with a full 256-entry palette. Grouping palette entries by RGB
   value gave **exactly 64 distinct colours, each stored under exactly 4 different palette indices**
   (e.g. RGB (229,161,126) = indices 0, 65, 111, 199). The four copies look identical on screen, so *which of the four
   indices a pixel uses* is an invisible 2-bit channel (palette-alias / "duplicate colour" stego).
3. **Rendering that channel makes it visible.** Mapping each pixel to "rank of its alias within its colour group"
   (`rank.png`) and "is this the non-dominant alias" (`nondom.png`) produced images in which a pixel-font text page appears in the
   title band and above the window, and a large dense, noisy square below it. The page (re-read from `nondom.png`
   while writing this up; the code is the authority) says, in 5x7-font capitals:

   ```
   INVENTORY REGISTER / ALIASES / ONE INK PER CELL
   208 SQUARE AT 78,40 / FIRST 16 ROWS-COLS RAILS
   YIJ = RI<CJ<XIJ>> / PERMUTATIONS OF FOUR INKS
   ANCHOR 16X16: X=SHA256 ASCII JSON [I,J]
   FIRST BYTE MOD 4 / COMPACT JSON / R0 GAUGE ID...
   DATA ROW COLS 0:7 X=J MOD4
   DATA COL ROWS 0:7 X=I MOD4
   GROUPS OF FOUR QUADS / INDICES MSB AT 8:11
   CHECK SUM MOD4, XOR, 3,2 AT 12:15
   INNER 192 / DRWR U16 LENGTH
   ```
   That is a complete decoding spec for a 208x208 field of "inks" (cells of 8x8 pixels, ink = which of the 4 aliases the cell's
   pixels use, at cell offset row 78, col 40 of the 288x288-cell image).

## 2. Mathematical/Technical Approach

The challenge is a **four-layer onion**; each layer's output is the key (or the instructions) for the next.

### Layer A — palette-alias channel -> a 192x192 field of base-4 digits
* The 2304x2304 image is a 288x288 grid of 8x8 pixel cells. Inside the 208x208 square at cell (78,40), all 64 pixels of a
  cell use the *same ink* (alias class). Because alias numbers are arbitrary per colour, the 4 aliases of colour k have to be
  **aligned to global ink labels 0..3**. This was done by a co-occurrence matrix `W[i][j]` (palette indices i,j appearing in the same cell) and
  a greedy alignment of each colour's 4 aliases to the 4 labels by maximum co-occurrence (`purity 1.0`, 0 inconsistent cells = alignment is exact).
* Each cell value is then scrambled: `Y[i][j] = R_i( C_j( X[i][j] ) )` where `R_i`, `C_j` are unknown permutations of the four inks, one per row
  and one per column ("YIJ = RI<CJ<XIJ>>"). The true values X are only known on:
  * a 16x16 **anchor** block (rows/cols 0..15): `X[i][j] = SHA256(json.dumps([i,j], separators=(',',':')))[0] mod 4`;
  * **data rows** (rows 16..207), columns 0..7: `X = j mod 4`, and **data columns** (cols 16..207), rows 0..7: `X = i mod 4`.
* Solving (gauge: `R_0 = identity`): a depth-first backtracking search over the 24 permutations per anchor row, intersecting column-permutation
  candidates until every anchor cell is consistent (unique solution: every column ended up with exactly one candidate permutation);
  then each remaining row permutation is uniquely fixed by its 8 known columns, each remaining column permutation by its 8 known rows.
* Self-check (the "rails"): after undoing the permutations, each row/column carries a 16-digit header: digits 8..11 are the line's
  logical index in base 4 (MSB first, 0..191) and digits 12..15 are `[sum mod 4, xor of the 4 digits, 3, 2]`. All 192+192 lines passed,
  and the indices formed a permutation of 0..191 -- this also un-shuffles the physical row/column order. Placing `X[i][j]` at `[rowindex][colindex]` gives a 192x192 digit matrix;
  4 base-4 digits per byte (weights 64,16,4,1) => **9216 bytes**, starting with the magic `DRWR`.

### Layer B — "DRWR" payload: three orthogonal 16x16 grids (SAT)
Payload = `"DRWR"` + u16 length (4713) + JSON + 256 records of 9 bytes (`gA<<8|gB<<4|gC` as u16, three u16 candidate masks A,B,C, one relation byte).
The JSON says (verbatim from the decoded file): three grids A,B,C over symbols 0..15, each *all-different within every row, every column and
every group of its own group-label map* (Sudoku-like "gerechte" Latin squares), every pair of grids *orthogonal* (each ordered symbol pair occurs exactly once),
each cell must use a symbol from its candidate mask (8 of 16 symbols per grid per cell) and satisfy
`(3A+5B+7C+AB+BC+CA) mod 13 = relation`; the finished grids must hash to `grid_sha256 = e1282c45...`.
* Per cell this leaves a list of admissible triples (A,B,C); total 10,564 triples over 256 cells (min 24, max 75 per cell).
* This is an **exact-cover / SAT problem**: choose exactly one triple per cell such that every (grid, row, symbol), (grid, column, symbol),
  (grid, group, symbol) and every (grid pair, symbol pair) is covered exactly once. Pure constraint propagation made zero progress
  (see Dead Ends). The winning encoding is in `g.py` (variables for cell/grid/value + triple variables, pairwise "at most one" / "at least one" for each key,
  solved with CaDiCaL via `pysat`): ~20 s in the original run, ~2.5 s on re-run, and the resulting grids hash to the required `grid_sha256`.

### Layer C — minimum-cost transversal and HMAC envelope
"Select 16 cells, one in each row, column, each of the three group labels and each of the three symbol values; minimise
`sum( ((mA*131+mB*137+mC*149+gA*73+gB*193+gC*211) XOR (r*257+c*19+A*37+B*41+C*43)) mod 65521 )`." That is an 8-dimensional assignment problem with
256 binary variables, solved with OR-tools CP-SAT (`h.py`): OPTIMAL cost **467324 = the stated `minimum_cost`**.
The "material" is the compact JSON `[gridA, gridB, gridC, [[r,c,A,B,C,gA,gB,gC], ...ascending row]]`; the envelope is
`key = SHA256(material)`, keystream = concatenation of `HMAC-SHA256(key, counter_u32_be)` for counter 0,1,..., plaintext = ciphertext XOR keystream, checked
against a stored SHA-256 (`3c082ad8...`). The plaintext (1769 bytes) is the next JSON puzzle.

### Layer D — Reed-Muller decoding of a damaged Boolean function
The layer-2 JSON describes a Boolean function F on 10 variables, `F(x) = XOR of coefficient * (square-free monomial of degree <= 4)` (monomial id = bitmask of its variables,
386 monomials), i.e. a **codeword of the Reed-Muller code RM(4,10)** (length 1024, minimum distance 2^(10-4) = 64).
Three "views" store the 1024-bit truth table in a scrambled order (`bit j` of the view belongs to input `x = (a*j+b) mod 1024`, `a` odd so it is a bijection;
(a,b) = (127,613), (63,902), (197,91); bytes MSB first). Every view has the *same* 28 inverted truth values plus 7 *view-specific* extra inversions.
* Undo the index scrambling, take a bitwise **majority of the 3 views**: the 7 disjoint private flips disappear, leaving the true table with the 28 common errors.
* 28 < 32 = d/2, so unique decoding is possible: **Reed's majority-logic decoding.** For d = 4 down to 0, for each monomial m of degree d,
  XOR the word over every translate of the cube `span(m)` (there are 2^(10-d) of them; each parity is a vote for the coefficient of m) and take the majority;
  then subtract the recovered degree-d part from the word and continue to lower degrees. The residual word has weight exactly 28 (= the promised distance; each view is 35 = 28+7 away), confirming correctness.
* Final envelope: `key = SHA256(json([[m, coef(m)] for m in ascending masks with popcount<=4]))`, same HMAC-SHA256 counter stream, ciphertext 41 bytes =>
  the flag, checked against `sealed.sha256 = b1e29535...`.

## 3. Implementation (actual code, in code blocks, with filenames)

Run order: `a.py` (census) -> `b.py` (render channel) -> `c.py` (decode field) -> `g.py` (SAT) -> `h.py` (transversal + decrypt) -> `i.py` (Reed-Muller + decrypt).
`d.py`, `e.py`, `f.py` are the abandoned attempts (see section 5).
All scripts take the PNG path and/or an output directory as arguments (originally `$S/st`).

#### `scripts/a.py`

```python
import sys,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3)
h=np.bincount(a.ravel(),minlength=256);g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
print(len(g))
for c,ix in g.items():print(c,[(i,int(h[i])) for i in ix])
# scale check
for k in(2,3,4):
    b=a[:2304//k*k,:2304//k*k];print('scale',k,(b==np.repeat(np.repeat(b[::k,::k],k,0),k,1)).mean())
rgb=p[a];
for k in(2,3,4):print('rgbscale',k,(rgb==np.repeat(np.repeat(rgb[::k,::k],k,0),k,1)).all(2).mean())
print(a[:6,:24])
```

#### `scripts/b.py`

```python
import sys,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3);O=sys.argv[2]
g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
rk=np.zeros(256,int);dom=np.zeros(256,bool);h=np.bincount(a.ravel(),minlength=256)
for ix in g.values():
    for r,i in enumerate(ix):rk[i]=r
    dom[max(ix,key=lambda i:h[i])]=1
R=rk[a];N=~dom[a]
Image.fromarray((R*85).astype('uint8')).save(O+'/rank.png');Image.fromarray((N*255).astype('uint8')).save(O+'/nondom.png')
print('dom ranks',Counter(int(rk[i]) for i in range(256) if dom[i]))
d=N.reshape(36,64,36,64).mean((1,3));np.set_printoptions(linewidth=250,precision=2)
print((d*100).astype(int))
b=R[::2,::2];print('rank 2x2 const',(R==np.repeat(np.repeat(b,2,0),2,1)).mean())
```

#### `scripts/c.py`

```python
import sys,json,hashlib,itertools,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3);O=sys.argv[2]
g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
G=list(g.values());col=np.zeros(256,int)
for k,ix in enumerate(G):
    for i in ix:col[i]=k
n=288;cells=a.reshape(n,8,n,8).transpose(0,2,1,3).reshape(n,n,64)
W=np.zeros((256,256));bad=0
sub=cells[78:286,40:248].reshape(-1,64)
for c in sub:
    u=np.unique(c)
    if len(set(col[u]))!=len(u):bad+=1;continue
    W[np.ix_(u,u)]+=1
print('cells w/ inconsistent alias',bad)
# greedy align colours to inks
lab=-np.ones(256,int);k0=max(range(64),key=lambda k:W[G[k]].sum())
for r,i in enumerate(G[k0]):lab[i]=r
todo=set(range(64))-{k0}
while todo:
    best=None
    for k in todo:
        M=np.array([[W[i][lab==r].sum() for r in range(4)] for i in G[k]])
        s=sorted(((sum(M[x,q[x]] for x in range(4)),q) for q in itertools.permutations(range(4))),reverse=True)
        v=(s[0][0]-s[1][0],k,s[0][1],s[0][0]/max(M.sum(),1))
        if best is None or v[0]>best[0]:best=v
    _,k,q,f=best
    if best[0]<5 or f<.99:print('weak',best)
    for x in range(4):lab[G[k][x]]=q[x]
    todo.remove(k)
L=lab[cells];Y=np.zeros((n,n),int);pur=np.zeros((n,n))
for y in range(n):
    for x in range(n):
        c=np.bincount(L[y,x],minlength=4);Y[y,x]=c.argmax();pur[y,x]=c.max()/64
print('purity',pur[78:286,40:248].min(),pur.min());Y=Y[78:286,40:248]
P=list(itertools.permutations(range(4)));X=lambda i,j:hashlib.sha256(json.dumps([i,j],separators=(',',':')).encode()).digest()[0]%4
A=[[X(i,j) for j in range(16)] for i in range(16)]
C=[None]*208;R=[None]*208;R[0]=(0,1,2,3)
# anchors: brute alternating, start guesses from R0 via search over R1..R3
def fit(pairs,compose):  # returns perms consistent with all
    return [q for q in P if all(compose(q,x)==y for x,y in pairs)]
def anchors():
    def rec(i,Cc):
        if i==16:return [R[:16],Cc]
        for q in P:
            N=[]
            inv=[q.index(v) for v in range(4)]
            for j in range(16):
                f=[c for c in Cc[j] if c[A[i][j]]==inv[Y[i,j]]]
                if not f:break
                N.append(f)
            else:
                R[i]=q;r=rec(i+1,N)
                if r:return r
    N=[[c for c in P if c[A[0][j]]==Y[0,j]] for j in range(16)]
    return rec(1,N)
r=anchors();assert r,'anchor fail'
R[:16]=r[0];print('col cands',[len(c) for c in r[1]]);C[:16]=[c[0] for c in r[1]]
idx={}
def rail(v,known):
    q=v[8:12];ck=v[12:16];s=sum(q)%4;x=q[0]^q[1]^q[2]^q[3]
    return ck==[s,x,3,2]
ri=[];ci=[]
for i in range(16,208):
    f=[q for q in P if all(q[C[j][j%4]]==Y[i,j] for j in range(8))];assert len(f)==1,(i,len(f));R[i]=f[0]
    v=[C[j].index(R[i].index(Y[i,j])) for j in range(16)];assert rail(v,0),v;ri.append(v[8]*64+v[9]*16+v[10]*4+v[11])
for j in range(16,208):
    f=[q for q in P if all(R[i][q[i%4]]==Y[i,j] for i in range(8))];assert len(f)==1,(j,len(f));C[j]=f[0]
    v=[C[j].index(R[i].index(Y[i,j])) for i in range(16)];assert rail(v,0),v;ci.append(v[8]*64+v[9]*16+v[10]*4+v[11])
print(sorted(ri)==list(range(192)),sorted(ci)==list(range(192)),max(ri))
D=np.zeros((192,192),int)
for i in range(192):
    for j in range(192):D[ri[i],ci[j]]=C[j+16].index(R[i+16].index(Y[i+16,j+16]))
q=D.ravel().reshape(-1,4);b=bytes((q@[64,16,4,1]).astype('uint8'));open(O+'/inner.bin','wb').write(b)
print(len(b),b.find(b'DRWR'),b[:300]);l=int.from_bytes(b[4:6],'big');print(l,b[6:6+l][:3000])
```

#### `scripts/g.py`

```python
import sys,json,hashlib,time
from collections import defaultdict
from pysat.solvers import Solver
O=sys.argv[1];name=sys.argv[2];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
nv=0
def new():
    global nv;nv+=1;return nv
cl=[];X={};PR=defaultdict(list);GR=defaultdict(list)
for i,r in enumerate(rec):
    R,C=divmod(i,16);ts=[(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]]
    for n in range(3):
        for v in {t[n] for t in ts}:
            X[i,n,v]=w=new()
            for k in(('r',n,R,v),('c',n,C,v),('g',n,r[n],v)):GR[k].append(w)
    sup=defaultdict(list);tv=[]
    for t in ts:
        w=new();tv.append(w)
        for n in range(3):cl.append([-w,X[i,n,t[n]]]);sup[n,t[n]].append(w)
        for m,n in((0,1),(0,2),(1,2)):sup[m,n,t[m],t[n]].append(w)
    cl.append(tv)
    for k,s in sup.items():
        if len(k)==2:cl.append([-X[i,k[0],k[1]]]+s)
        else:
            p=new();PR[k].append(p);cl.append([-p]+s)
            for w in s:cl.append([-w,p])
            cl.append([p,-X[i,k[0],k[2]],-X[i,k[1],k[3]]])
    for n in range(3):GR['cell',i,n]=[X[i,n,v] for v in {t[n] for t in ts}]
for D in(GR,PR):
    for v in D.values():
        cl.append(v)
        cl+=[[-v[a],-v[b]] for a in range(len(v)) for b in range(a)]
print(nv,len(cl),flush=True);t0=time.time()
s=Solver(name=name,bootstrap_with=cl);print(s.solve(),time.time()-t0,flush=True);M=set(x for x in s.get_model() if x>0)
G=[[[next(v for v in range(16) if X.get((r*16+c,n,v)) in M) for c in range(16)] for r in range(16)] for n in range(3)]
print(hashlib.sha256(json.dumps(G,separators=(',',':')).encode()).hexdigest()==J['grid_sha256']);json.dump(G,open(O+'/grid.json','w'))
```

#### `scripts/h.py`

```python
import sys,json,hashlib,hmac
from collections import defaultdict
from ortools.sat.python import cp_model
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:];G=json.load(open(O+'/grid.json'))
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(256)];cost=[];K=defaultdict(list);rows=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');gA,gB,gC=g>>8&15,g>>4&15,g&15;mA,mB,mC=(int.from_bytes(q[k:k+2],'big') for k in(2,4,6))
    r,c=divmod(i,16);A,B,C=(G[n][r][c] for n in range(3));rows.append([r,c,A,B,C,gA,gB,gC])
    cost.append(((mA*131+mB*137+mC*149+gA*73+gB*193+gC*211)^(r*257+c*19+A*37+B*41+C*43))%65521)
    for n,v in enumerate(rows[-1]):K[n,v].append(x[i])
for v in K.values():m.AddExactlyOne(v)
m.Minimize(sum(a*b for a,b in zip(cost,x)));s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=60
st=s.Solve(m);print(s.StatusName(st),s.ObjectiveValue(),J['minimum_cost'],s.WallTime())
W=[rows[i] for i in range(256) if s.Value(x[i])]
key=hashlib.sha256(json.dumps([*G,W],separators=(',',':')).encode()).digest();E=J['sealed'];ct=bytes.fromhex(E['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest(),{k:v for k,v in E.items() if k!='ciphertext'},len(pt));print(pt[:4000]);open(O+'/plain.bin','wb').write(pt)
```

#### `scripts/i.py`

```python
import sys,json,hashlib,hmac
J=json.load(open(sys.argv[1]+'/plain.bin'));N=1024
V=[]
for v in J['views']:
    b=bytes.fromhex(v['data']);t=[0]*N
    for j in range(N):t[(v['a']*j+v['b'])%N]=b[j>>3]>>(7-j%8)&1
    V.append(t)
M=[int(sum(z)>=2) for z in zip(*V)];w=M[:];co={}
for d in range(4,-1,-1):
    for m in [m for m in range(N) if m.bit_count()==d]:
        cn=[0]*N
        for x in range(N):cn[x&~m]^=w[x]
        ones=sum(cn[y] for y in range(N) if y&m==0);co[m]=int(2*ones>(N>>d))
    for m,c in co.items():
        if c and m.bit_count()==d:
            for x in range(N):w[x]^=(x&m==m)
print('distance',sum(w),[sum((a^b^e) for a,b,e in zip(M,w,t)) for t in V])
key=hashlib.sha256(json.dumps([[m,co[m]] for m in sorted(co)],separators=(',',':')).encode()).digest();E=J['sealed'];ct=bytes.fromhex(E['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest()==E['sha256'],pt)
```

## 4. Flag Discovery & Verification

`i.py` output (also reproduced on re-run):

```
distance 28 [35, 35, 35]
True b'BYPASS_CTF{l457_5p00n_54v3d_c1v1l1z4710n}'
```

Verification is cryptographic, not eyeballed: the decrypted bytes' SHA-256 equals the `sealed.sha256` stored in the decoded layer-2 JSON
(`b1e29535b2a04f7a8b6dac9edd57eb2a7430dc38dbb1e453a44e08c40df7739b`; `python3 -c "import hashlib;print(hashlib.sha256(b'BYPASS_CTF{l457_5p00n_54v3d_c1v1l1z4710n}').hexdigest())"` gives the same value).
Every earlier layer was also self-verifying (rail checksums = all pass, SAT grids matched `grid_sha256`, transversal cost matched `minimum_cost` 467324, layer-2 plaintext matched its SHA-256).
Leetspeak reading: "last spoon saved civilization" (matches the cover art).

## 5. Disconnects / Dead Ends

* **Standard stego sweep first, nothing:** exiftool/strings/chunk walk/`which zsteg binwalk steghide stegseek outguess tesseract` (steghide, zsteg, stegseek, pngcheck, outguess were not installed;
  binwalk, exiftool, tesseract were) -> PNG was structurally clean. There was no RGB-LSB attempt (the file is a palette image); the decisive observation was the duplicated palette entries.
* **Palette-alias channel needed to be *seen*:** the first renders (`rank.png`, `nondom.png`, then re-viewed together) were needed to discover the hidden text page and the exact geometry
  (8-px cells, 208x208 at (78,40)); `a.py` also tested whether the picture is a pixel-replicated upscale (`scale k` / `rgbscale k`: 71% match at k=2, 48% at k=3, 44% at k=4), which was inconclusive, so the cell geometry had to come from the hidden spec.
* **CP-SAT exact cover (`d.py`) was far too slow.** The first attempt at the three-grid problem used OR-tools CP-SAT with a 500 s limit; it was moved to the background, printed nothing (Python output buffering). It was killed once the SAT solver finished.
* **Constraint propagation alone (`e.py`)** — hidden-single / naked-single elimination over the 10,564 candidate triples — removed *nothing* (`start 10564 ... end 10564 solved 0`).
* **Algebraic shortcut over GF(16) (`f.py`) failed:** the hope was that the grids were built from a field construction (`lambda*c XOR r` over x^4+x+1 / x^4+x^3+1 / ...) so the grids could be written down without search. The group-label maps printed as irregular (not Latin; "latin False False"), and pairs of group-label maps take only 156/163/171 distinct value pairs (not 256), so they are not orthogonal either; the shortcut was dropped.
* **What finally worked** was racing a second solver family: `g.py` with `pysat` (CaDiCaL 1.9.5) cracked it in 20 s while CP-SAT was still grinding.
* Layer D (Reed-Muller) worked first time: majority-of-3 + Reed decoding gave the exact promised distance of 28.

The abandoned attempts, verbatim:

#### `scripts/d.py`

```python
import sys,json,hashlib,hmac,itertools
from collections import defaultdict
from ortools.sat.python import cp_model
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
print({k:(v if len(str(v))<300 else len(str(v))) for k,v in J.items() if k not in('layout','transversal')},J['sealed'].keys(),len(rest),rest[2304:2340])
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
T=[[(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]] for r in rec]
print('triples',sum(map(len,T)),min(map(len,T)),max(map(len,T)))
def cover(T):
    D=defaultdict(list)
    for i,ts in enumerate(T):
        r,c=divmod(i,16);g=rec[i]
        for t in ts:
            k=(i,t);D['cell',i].append(k)
            for n in range(3):D['r',n,r,t[n]].append(k);D['c',n,c,t[n]].append(k);D['g',n,g[n],t[n]].append(k)
            for m,n in((0,1),(0,2),(1,2)):D['p',m,n,t[m],t[n]].append(k)
    return D
m=cp_model.CpModel();V={(i,t):m.NewBoolVar('') for i,ts in enumerate(T) for t in ts}
D=cover(T);print(len(D),256+9*256+3*256)
for v in D.values():m.AddExactlyOne(V[k] for k in v)
s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=500
st=s.Solve(m);print('grid',s.StatusName(st),s.WallTime())
if st not in(2,4):sys.exit()
sol=[next(t for t in T[i] if s.Value(V[i,t])) for i in range(256)]
G=[[[sol[r*16+c][n] for c in range(16)] for r in range(16)] for n in range(3)]
cj=lambda o:json.dumps(o,separators=(',',':')).encode()
print('grid sha',hashlib.sha256(cj(G)).hexdigest(),J['grid_sha256'])
m=cp_model.CpModel();x=[m.NewBoolVar('') for _ in range(256)];cost=[];K=defaultdict(list)
for i in range(256):
    r,c=divmod(i,16);gA,gB,gC,mA,mB,mC,_=rec[i];A,Bb,C=sol[i]
    cost.append(((mA*131+mB*137+mC*149+gA*73+gB*193+gC*211)^(r*257+c*19+A*37+Bb*41+C*43))%65521)
    for n,v in enumerate((r,c,gA,gB,gC,A,Bb,C)):K[n,v].append(x[i])
for v in K.values():m.AddExactlyOne(v)
m.Minimize(sum(a*b for a,b in zip(cost,x)));s=cp_model.CpSolver();s.parameters.num_workers=10;s.parameters.max_time_in_seconds=400
st=s.Solve(m);print('transversal',s.StatusName(st),s.ObjectiveValue(),J['minimum_cost'])
W=[[*divmod(i,16),*sol[i],*rec[i][:3]] for i in range(256) if s.Value(x[i])]
mat=cj([G[0],G[1],G[2],W]);key=hashlib.sha256(mat).digest();ct=bytes.fromhex(J['sealed']['ciphertext'])
ks=b''.join(hmac.new(key,i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks));print(hashlib.sha256(pt).hexdigest(),[v for k,v in J['sealed'].items() if k!='ciphertext']);print(pt[:3000]);open(O+'/plain.bin','wb').write(pt)
```

#### `scripts/e.py`

```python
import sys,json,hashlib
from collections import defaultdict,Counter
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');J=json.loads(b[6:6+l]);rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
B=lambda m:[v for v in range(16) if m>>v&1]
T=[{(x,y,z) for x in B(r[3]) for y in B(r[4]) for z in B(r[5]) if (3*x+5*y+7*z+x*y+y*z+z*x)%13==r[6]} for r in rec]
def keys(i,t):
    r,c=divmod(i,16);g=rec[i];o=[]
    for n in range(3):o+=[('r',n,r,t[n]),('c',n,c,t[n]),('g',n,g[n],t[n])]
    return o+[('p',m,n,t[m],t[n]) for m,n in((0,1),(0,2),(1,2))]
print('start',sum(map(len,T)),Counter(map(len,T)))
while 1:
    n0=sum(map(len,T));D=defaultdict(set)
    for i in range(256):
        for t in T[i]:
            for k in keys(i,t):D[k].add(i)
    # hidden: key only possible in one cell
    for k,s in D.items():
        if len(s)==1:
            i=next(iter(s));T[i]={t for t in T[i] if k in keys(i,t)}
    # each cell: keys common to all its triples are taken -> remove elsewhere
    for i in range(256):
        if not T[i]:print('contradiction',i);sys.exit()
        cm=set.intersection(*(set(keys(i,t)) for t in T[i]))
        for k in cm:
            for j in D[k]:
                if j!=i:T[j]={t for t in T[j] if k not in keys(j,t)}
    n=sum(map(len,T))
    if n==n0:break
print('end',n,'solved',sum(len(t)==1 for t in T))
if n==256:
    s=[next(iter(t)) for t in T];G=[[[s[r*16+c][k] for c in range(16)] for r in range(16)] for k in range(3)]
    print(hashlib.sha256(json.dumps(G,separators=(',',':')).encode()).hexdigest()==J['grid_sha256'])
```

#### `scripts/f.py`

```python
import sys,itertools
from collections import defaultdict,Counter
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
for n in range(3):
    print('group',n);[print(' '.join('%2d'%rec[r*16+c][n] for c in range(16))) for r in range(16)]
    print('latin',all(len({rec[r*16+c][n] for c in range(16)})==16 for r in range(16)),all(len({rec[r*16+c][n] for r in range(16)})==16 for c in range(16)))
for m,n in((0,1),(0,2),(1,2)):print('orth',m,n,len({(x[m],x[n]) for x in rec}))
print('mask sizes',[Counter(x[k].bit_count() for x in rec) for k in(3,4,5)])
def gm(a,b,p):
    r=0
    while b:
        if b&1:r^=a
        a<<=1
        if a&16:a^=p
        b>>=1
    return r
for p in(0x13,0x19,0x1f):
  for lam in range(1,16):
    for k in range(3):
        A=[65535]*16;Gc=defaultdict(set)
        for i,x in enumerate(rec):
            r,c=divmod(i,16);L=r^gm(lam,c,p);A[L]&=x[3+k];Gc[L].add(x[k])
        if all(A):print('poly',hex(p),'lam',lam,'grid',k,[bin(m).count('1') for m in A])
        if all(len(s)==1 for s in Gc.values()):print('group',k,'is class',hex(p),lam)
```

