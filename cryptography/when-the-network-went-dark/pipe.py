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
