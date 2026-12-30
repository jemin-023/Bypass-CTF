#Extension Field Bus
from g import *
EXP=[0]*512;LOG=[0]*256;x=1
for i in range(255):
  EXP[i]=x;LOG[x]=i;x^=x<<1;x^=0x11b if x&0x100 else 0
for i in range(255,512):EXP[i]=EXP[i-255]
mul=lambda a,b:0 if a==0 or b==0 else EXP[LOG[a]+LOG[b]]
inv=lambda a:EXP[255-LOG[a]]
def gsolve(A,b):
  n=len(A[0]);R=[list(r)+[z] for r,z in zip(A,b)];k=0
  for c in range(n):
    z=next((i for i in range(k,len(R)) if R[i][c]),None)
    if z is None:return None
    R[k],R[z]=R[z],R[k];v=inv(R[k][c]);R[k]=[mul(q,v) for q in R[k]]
    for i in range(len(R)):
      if i!=k and R[i][c]:w=R[i][c];R[i]=[q^mul(w,u) for q,u in zip(R[i],R[k])]
    k+=1
  if any(r[-1] for r in R[n:]):return None
  return [R[i][-1] for i in range(n)]
def solve(o):
  j=o[0]['json'];P=j['probes'];n=len(P[0][0]);random.seed(1);R=[]
  # check gen: 3 is generator for 0x11b
  for i in range(n):
    E=[(x+[1],y[i]) for x,y in P];b=(0,)
    for _ in range(2000):
      s=random.sample(E,n+1);z=gsolve([a for a,_ in s],[c for _,c in s])
      if z:
        c=0
        for a,y in E:
          t=0
          for u,v in zip(a,z):t^=mul(u,v)
          c+=t==y
        if c>b[0]:b=(c,z)
    R.append(b[1]);print(i,b[0])
  out=[]
  for t in j['target']:out+=gsolve([r[:n] for r in R],[t[i]^R[i][n] for i in range(n)])
  return bytes(out).rstrip(b'\0').decode('latin1')
