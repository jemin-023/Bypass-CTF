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
