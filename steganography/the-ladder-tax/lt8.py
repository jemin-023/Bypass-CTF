import pickle,numpy as np,json,hashlib,hmac,struct
M=pickle.load(open('/tmp/lt/M.pkl','rb'));D=np.load('/tmp/lt/D.npy');N=43;BIG=100000;INF=2**31-1
def cost(r,c,lad):
  v=int(M[r,c]);return (v%16+(4 if lad else 0))*BIG+((131*r+197*c+53*v)^((r+1)*(c+1)))%997,(((r+1)*(c+1))^v)%11
d=int(np.argmin(D[42,42,4,6,:2,22,5]));state=(42,42,4,6,d,22,5);path=[(42,42,0)];
val=int(D[state])
while state[:2]!=(0,0):
  r,c,lr,ld,d,ch,st=state;found=None
  for dr,dc,lad in [(0,1,0),(1,0,0),(0,3,1),(3,0,1)]:
    pr,pc=r-dr,c-dc
    if pr<0 or pc<0:continue
    md=0 if dc else 1
    if md!=d:continue
    if lad and not (int(M[pr,pc])&(16 if dc else 32)):continue
    cs,s=cost(r,c,lad);plr=lr-(lad and dc>0);pld=ld-(lad and dr>0)
    if plr<0 or pld<0:continue
    for pd in range(3):
      pch=ch-(0 if pd in(2,d) else 1)
      if pch<0:continue
      ps=(st-s)%11;cand=(pr,pc,plr,pld,pd,pch,ps)
      if D[cand]!=INF and D[cand]+cs==val:found=(cand,lad);break
    if found:break
  state,lad=found;path[-1]=(r,c,lad);val=int(D[state]);path.append((state[0],state[1],0))
path=path[::-1];path[0]=(0,0,0)
mat=json.dumps([list(x) for x in path],separators=(',',':'));print(len(path),mat[:200])
j=json.load(open('/tmp/lt/ldr.json'));ct=bytes.fromhex(j['sealed']['ciphertext'])
key=hashlib.sha256(mat.encode()).digest();st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,struct.pack('>I',i),'sha256').digest();i+=1
pt=bytes(a^b for a,b in zip(ct,st));print(pt,hashlib.sha256(pt).hexdigest()==j['sealed']['sha256'])
