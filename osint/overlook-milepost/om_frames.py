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
