#Composite-Ring Cipher
from g import *
def solve(o):
  j=o[0]['json'];m=j['modulus'];P=j['probes'];n=6;R=[];random.seed(1)
  for i in range(n):
    E=[(x+[1],y[i]) for x,y in P];b=(0,)
    for _ in range(3000):
      z=msolve2(*map(list,zip(*random.sample(E,n+1))),m)
      if z:
        c=sum((sum(a*w for a,w in zip(x,z))-y)%m==0 for x,y in E)
        if c>b[0]:b=(c,z)
    R.append(b[1]);print(i,b[0])
  out=b''
  for t in j['target']:
    x=msolve2([r[:n] for r in R],[(t[i]-R[i][n])%m for i in range(n)],m);out+=b''.join(struct.pack('>H',v) for v in x)
  return out.rstrip(b'\0').decode('latin1')
