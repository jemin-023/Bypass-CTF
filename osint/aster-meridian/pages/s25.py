from lib import *;import itertools,random
from fractions import Fraction as Fr
A=load(25);P=A[0][1]['preferences.json'];L,R,C=P['left_preferences'],P['right_preferences'],P['costs'];n=9
rl=[[0]*n for _ in range(n)];rr=[[0]*n for _ in range(n)]
for i in range(n):
  for k,j in enumerate(L[i]):rl[i][j]=k
  for k,j in enumerate(R[i]):rr[i][j]=k
best=None
for pm in itertools.permutations(range(n)):
  inv=[0]*n
  for i,j in enumerate(pm):inv[j]=i
  st=True
  for i in range(n):
    ri=rl[i][pm[i]]
    for j in L[i][:ri]:
      if rr[j][i]<rr[j][inv[j]]:st=False;break
    if not st:break
  if st:
    c=sum(C[i][pm[i]] for i in range(n))
    if best is None or (c,pm)<best:best=(c,pm)
a1='%d|%s'%(best[0],','.join(map(str,best[1])));print(a1)
o=A[1][1]['observations.json'];ctl=[(x,y,Fr(u),Fr(v)) for x,y,u,v in o['control']]
def solve(rows):
  M=[r[:] for r in rows];m=len(M[0])-1
  for c in range(m):
    k=next((i for i in range(c,len(M)) if M[i][c]!=0),None)
    if k is None:return None
    M[c],M[k]=M[k],M[c];M[c]=[x/M[c][c] for x in M[c]]
    for i in range(len(M)):
      if i!=c and M[i][c]!=0:f=M[i][c];M[i]=[a-f*b for a,b in zip(M[i],M[c])]
  return [M[i][m] for i in range(m)]
# unknowns a,b,c,d,e,f,g,h: u=(ax+by+c)/(gx+hy+101), v=(dx+ey+f)/(...)
def rows(x,y,u,v):
  return [[x,y,1,0,0,0,-u*x,-u*y,101*u],[0,0,0,x,y,1,-v*x,-v*y,101*v]]
app=lambda h,x,y:((h[0]*x+h[1]*y+h[2])/(h[6]*x+h[7]*y+101),(h[3]*x+h[4]*y+h[5])/(h[6]*x+h[7]*y+101)) if h[6]*x+h[7]*y+101!=0 else None
bestH=(0,)
for _ in range(500):
  s=random.sample(ctl,4);rw=[[Fr(v) for v in r] for c in s for r in rows(*c)]
  h=solve(rw)
  if h is None:continue
  k=sum(app(h,x,y)==(u,v) for x,y,u,v in ctl)
  if k>bestH[0]:bestH=(k,h)
print(bestH[0],len(ctl));h=bestH[1];ph=(Fr(o['photograph'][0]),Fr(o['photograph'][1]))
m=[(x,y) for x in range(1,12) for y in range(1,12) if app(h,x,y)==ph];print(m)
a2='%d,%d'%m[0];print(sha(a2)==o['answer_sha256']);save(25,[a1,a2])
