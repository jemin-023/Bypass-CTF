import sys;sys.path.insert(0,'/tmp/cy')
from fpylll import IntegerMatrix,LLL,BKZ
from fpylll.algorithms.bkz2 import BKZReduction
def kernel_basis(R,q):
  """lattice {w in Z^n: w R = 0 mod q}; R list of n rows (len m)"""
  n=len(R);m=len(R[0]);A=[list(r) for r in R];perm=list(range(n))
  # column-echelon on transposed: find pivot rows set P of size rank, solve others
  T=[[A[i][j]%q for i in range(n)] for j in range(m)]  # m x n
  piv=[];r=0
  for c in range(n):
    p=next((i for i in range(r,m) if T[i][c]),None)
    if p is None:continue
    T[r],T[p]=T[p],T[r];iv=pow(T[r][c],-1,q);T[r]=[x*iv%q for x in T[r]]
    for i in range(m):
      if i!=r and T[i][c]:f=T[i][c];T[i]=[(x-f*y)%q for x,y in zip(T[i],T[r])]
    piv.append(c);r+=1
    if r==m:break
  free=[c for c in range(n) if c not in piv];B=[]
  for c in free:
    v=[0]*n;v[c]=1
    for k,pc in enumerate(piv):v[pc]=(-T[k][c])%q
    B.append(v)
  for pc in piv:
    v=[0]*n;v[pc]=q;B.append(v)
  return B
def reduce(B,bs=0):
  M=IntegerMatrix.from_matrix(B);LLL.reduction(M)
  if bs:BKZ.reduction(M,BKZ.Param(block_size=bs,flags=BKZ.AUTO_ABORT))
  return [list(M[i]) for i in range(M.nrows)]
