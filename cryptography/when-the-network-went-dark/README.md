# When the Network Went Dark

**Category:** Cryptography · **Points:** 200

## Challenge Overview

A zip holding the generator `cordyceps.py` and its output `recovered_signal.json`: noisy captures under 12 different moduli, plus a sealed transmission (nonce, ciphertext, HMAC tag). Note the flag prefix is `BYPASS{`, not `BYPASS_CTF{`.

## Initial Insight

Every capture hides the same small "strain" matrix `Z` (144 rows, 6 columns, entries in [-2, 2]). Each modulus uses its own secret matrix and leaves out 12 of the 144 rows. One modulus alone is not enough, but all 12 together are.

## Approach (lattice reduction)

For modulus `q`, each kept row `t` gives

```
b_t = a_t · S_q + g_t · z_t   (mod q)
```

with `a_t` of length 38, `b_t` of length 6, known scalar `g_t`, secret matrix `S_q` and tiny `z_t`. Dividing by `g_t` shows that the columns of `Z` lie in the span of the 44 columns of `g^-1 [a | b]`, once we add unit vectors for the 12 missing rows. That span has dimension 56.

We glue the 12 spans together with the Chinese remainder theorem into one integer lattice modulo `Q = q_1 ··· q_12`. The hidden small vectors then stand out, and LLL finds them.

## Key Derivation & Decryption

1. LLL-reduce the combined lattice and keep the first 13 short vectors (about 4 minutes).
2. Saturate that span, so no integer vectors are missing.
3. Enumerate short vectors and keep those with all entries in [-2, 2]: the candidate strain columns.
4. Solve each `S_q` by linear algebra mod `q`.
5. For each choice of 6 columns, derive the key and test the HMAC.

```
key  = SHA-256("CORDYCEPS/2\0" || compact JSON [S matrices, sorted Z columns])
check: HMAC-SHA256(key, "verify\0" || nonce || ct) == tag
flag = ct XOR SHAKE256("radio\0" || key || nonce)
```

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

Needs `fpylll` and `sympy`.

**[`gam.py`](gam.py)**: builds the combined 12-modulus lattice

```python
import sys;sys.path.insert(0,'/tmp/cy')
from fpylll import IntegerMatrix,LLL
import math,time
def span_basis(Vrows,q):
  """row-echelon basis of span mod q"""
  T=[[x%q for x in r] for r in Vrows];out=[];n=len(T[0]);r=0
  for c in range(n):
    p=next((i for i in range(r,len(T)) if T[i][c]),None)
    if p is None:continue
    T[r],T[p]=T[p],T[r];iv=pow(T[r][c],-1,q);T[r]=[x*iv%q for x in T[r]]
    for i in range(len(T)):
      if i!=r and T[i][c]:f=T[i][c];T[i]=[(x-f*y)%q for x,y in zip(T[i],T[r])]
    r+=1
  return T[:r]
def gamma(caps,M=144):
  Qs=[q for q,_ in caps];Q=math.prod(Qs);gens=[]
  for q,rows in caps:
    P=sorted(r[0] for r in rows);O=[t for t in range(M) if t not in P];idx={t:i for i,t in enumerate(P)}
    cols=[[0]*M for _ in range(44)]
    for t,g,a,b in rows:
      gi=pow(g,-1,q)
      for c,x in enumerate(a+b):cols[c][t]=x*gi%q
    V=span_basis(cols+[[1 if k==t else 0 for k in range(M)] for t in O],q);assert len(V)==56,len(V)
    e=(Q//q)*pow(Q//q,-1,q)
    gens+=[[e*x%Q for x in v] for v in V]
  gens+=[[Q if k==t else 0 for k in range(M)] for t in range(M)]
  return gens,Q
```

**[`pipe.py`](pipe.py)**: reduce, saturate, enumerate, derive the key and check the tag

```python
import sys,json,hashlib,hmac,math,time,itertools,pickle
sys.path.insert(0,'/tmp/cy')
from gam import *
from fpylll import IntegerMatrix,LLL,GSO,Enumeration
from fractions import Fraction as F
import sympy
def step1(caps,cache):
  try:return pickle.load(open(cache,'rb'))
  except Exception:pass
  G,Q=gamma(caps);A=IntegerMatrix.from_matrix(G);LLL.reduction(A);R=[list(A[i]) for i in range(A.nrows) if any(A[i])][:13]
  pickle.dump(R,open(cache,'wb'));return R
def saturate(V):
  M=sympy.Matrix(V);R,piv=M.rref();R=R[:len(piv),:];n=M.shape[1];free=[c for c in range(n) if c not in piv]
  D=1
  for c in free:
    for r in range(len(piv)):D=sympy.ilcm(D,sympy.fraction(R[r,c])[1])
  D=int(D);Xn=[[int(R[r,c]*D) for c in free] for r in range(len(piv))]
  k=len(piv);m=len(free)
  # lattice y in Z^k with y Xn = 0 mod D: embed
  W=D*10**3;B=[[1 if j==i else 0 for j in range(k)]+[W*Xn[i][c] for c in range(m)] for i in range(k)]+[[0]*k+[W*D if c==cc else 0 for c in range(m)] for cc in range(m)]
  A=IntegerMatrix.from_matrix(B);LLL.reduction(A);Y=[list(A[i])[:k] for i in range(A.nrows) if any(A[i]) and all(x==0 for x in list(A[i])[k:])]
  out=[]
  for y in Y:
    v=[sum(F(y[r])*R[r,c] for r in range(k)) for c in range(n)];assert all(x.denominator==1 for x in v);out.append([int(x) for x in v])
  A=IntegerMatrix.from_matrix(out);LLL.reduction(A);return [list(A[i]) for i in range(A.nrows)]
def zcols(L):
  A=IntegerMatrix.from_matrix(L);Gs=GSO.Mat(A);Gs.update_gso();E=Enumeration(Gs,nr_solutions=4000);sols=E.enumerate(0,A.nrows,420,0)
  vs=set()
  for _,c in sols:
    v=tuple(sum(int(round(c[i]))*A[i][j] for i in range(A.nrows)) for j in range(A.ncols))
    if all(-2<=x<=2 for x in v) and any(v):
      s=next(1 if x>0 else -1 for x in v if x);vs.add(tuple(s*x for x in v))
  return sorted(vs)
def solve_S(caps,Hb):
  Ss=[]
  for q,rows in caps:
    A=[];B=[]
    for t,g,a,b in rows:A.append(a+[g*Hb[k][t]%q for k in range(len(Hb))]);B.append(b)
    # solve A X = B mod q (132 x 51), columns
    n=len(A[0]);T=[A[i]+B[i] for i in range(len(A))];T=[[x%q for x in r] for r in T];r=0;piv=[]
    for c in range(n):
      p=next((i for i in range(r,len(T)) if T[i][c]),None)
      if p is None:continue
      T[r],T[p]=T[p],T[r];iv=pow(T[r][c],-1,q);T[r]=[x*iv%q for x in T[r]]
      for i in range(len(T)):
        if i!=r and T[i][c]:f=T[i][c];T[i]=[(x-f*y)%q for x,y in zip(T[i],T[r])]
      piv.append(c);r+=1
    assert piv==list(range(n)),len(piv);assert all(all(x==0 for x in T[i][n:]) for i in range(n,len(T)))
    Ss.append([T[i][n:] for i in range(38)])
  return Ss
def key_of(Ss,Z):
  st=sorted([list(z) for z in Z]);packed=json.dumps([Ss,st],separators=(",",":")).encode();return hashlib.sha256(b"CORDYCEPS/2\x00"+packed).digest()
def unseal(tr,key):
  n,c,t=map(bytes.fromhex,tr)
  if hmac.digest(key,b"verify\x00"+n+c,"sha256")!=t:return None
  s=hashlib.shake_256(b"radio\x00"+key+n).digest(len(c));return bytes(a^b for a,b in zip(c,s))
def run(caps,tr,cache):
  t0=time.time();V=step1(caps,cache);print('step1',time.time()-t0,flush=True)
  L=saturate(V);print('sat',[round(math.sqrt(sum(x*x for x in v)),1) for v in L],flush=True)
  Z=zcols(L);print('z cols',len(Z),flush=True)
  Ss=solve_S(caps,L)
  for Zc in itertools.combinations(Z,6):
    k=key_of(Ss,Zc);f=unseal(tr,k)
    if f:print('FLAG',f);return f
  print('no key');return None
if __name__=='__main__':
  if sys.argv[1]=='sim':
    from sim import gen;import secrets
    d,H,Ss0,Es=gen(int(sys.argv[2]))
    st=[ (lambda v:[ (1 if next(x for x in v if x)>0 else -1)*x for x in v])([H[t][j] for t in range(144)]) for j in range(6)]
    key=key_of(Ss0,st);nonce=secrets.token_bytes(16);fl=b'TEST{ok}';s=hashlib.shake_256(b"radio\x00"+key+nonce).digest(len(fl));ct=bytes(a^b for a,b in zip(fl,s))
    tr=[nonce.hex(),ct.hex(),hmac.digest(key,b"verify\x00"+nonce+ct,"sha256").hex()]
    print('true z',sorted(st)==sorted([list(z) for z in st]))
    run(d['captures'],tr,f'/tmp/cy/sim{sys.argv[2]}.pkl')
  else:
    j=json.load(open('/tmp/dark/recovered_signal.json'));run(j['captures'],j['transmission'],'/tmp/cy/real.pkl')
```

Also in the scripts folder:

- [`lat.py`](lat.py): earlier lattice helpers from testing

## Result

Before touching the real file we built a copy of the challenge with known answers and confirmed there that attacking one modulus at a time fails and the combined lattice works. On the real data the authentication tag matched.

## Flag

`BYPASS{the_infection_outlived_the_network_bb44fd920c4bb893a5893dbd70065310}`
