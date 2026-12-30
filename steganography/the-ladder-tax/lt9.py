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
