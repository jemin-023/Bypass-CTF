import sys;sys.path.insert(0,'/tmp/s')
from g import *
from w_gf import mul,inv,gsolve
import sqlite3
def vol(path):
  c=sqlite3.connect(f'file:{path}?mode=ro',uri=True);v=json.loads(c.execute("select value from volume").fetchone()[0]);m=v['address_modulus']
  AP=c.execute("select logical,tag from address_probe").fetchall();b=(0,)
  for (s1,t1),(s2,t2) in itertools.combinations(AP,2):
    if (s1-s2)%m:
      a=(t1-t2)*pow(s1-s2,-1,m)%m;bb=(t1-a*s1)%m;b=max(b,(sum((a*s+bb-t)%m==0 for s,t in AP),a,bb))
  _,a,bb=b;ia=pow(a,-1,m);print('addr',b[0],len(AP))
  FP=c.execute("select station,power,value from field_probe").fetchall();X={}
  def pw(x,j):
    r=1
    for _ in range(j):r=mul(r,x)
    return r
  for st in sorted({r[0] for r in FP}):
    X[st]=max(range(1,256),key=lambda x:sum(pw(x,j)==val for s,j,val in FP if s==st))
  print('x',X,len(set(X.values())))
  BP=c.execute("select logical,physical from bus_probe").fetchall();W=len(BP[0][0]);pm=[];mk=[]
  for i in range(W):
    z=max((sum(l[p]^mm^i==ph[i] for l,ph in BP),p,mm) for p in range(W) for mm in range(256));pm.append(z[1]);mk.append(z[2])
  print('bus',pm,mk)
  H={t:d for t,d in c.execute("select tag,digest from stripe_hash")};L=v['stripe_data_lanes'];LB=v['lane_bytes'];S={}
  rows=collections.defaultdict(lambda:collections.defaultdict(list))
  for t,st,cp,body,ck in c.execute("select tag,station,copy,body,checksum from sectors"):
    if zlib.crc32(body)!=ck:continue
    lg=bytearray(len(body))
    for k in range(len(body)):
      ws=k-k%W;i=k%W;lg[ws+pm[i]]=body[k]^mk[i]^((t*17+st*11+ws+i)&255)
    if bytes(lg) not in rows[t][st]:rows[t][st].append(bytes(lg))
  for t in H:
    found=None
    opts=[(st,b) for st,l in rows[t].items() for b in l]
    for comb in itertools.combinations(opts,L):
      if len({st for st,_ in comb})<L:continue
      xs=[X[st] for st,_ in comb];A=[[pw(x,j) for j in range(L)] for x in xs]
      lanes=[bytearray(LB) for _ in range(L)]
      # solve per column
      ok=True
      for col in range(LB):
        z=gsolve(A,[b[col] for _,b in comb])
        if z is None:ok=False;break
        for j in range(L):lanes[j][col]=z[j]
      if not ok:continue
      blob=b''.join(lanes)
      if hashlib.sha256(blob).digest()==H[t]:found=blob;break
    if found is None:print('MISS',t,{st:len(l) for st,l in rows[t].items()});return None
    S[(t-bb)*ia%m]=found
  data=b''.join(S[k] for k in sorted(S))[:v['compressed_bytes']];out=zlib.decompress(data);print('inner ok',hashlib.sha256(out).hexdigest()==v['inner_sha256'],len(out),out[:16])
  return out
if __name__=='__main__':
  p=sys.argv[1];n=0
  while True:
    o=vol(p);n+=1
    if o is None:break
    p=f'/tmp/b/v{n}.sqlite';open(p,'wb').write(o)
    if not o.startswith(b'SQLite format'):print('END',o[:300]);break
    c=sqlite3.connect(f'file:{p}?mode=ro',uri=True);print('tables',[r[0] for r in c.execute("select name from sqlite_master")])
