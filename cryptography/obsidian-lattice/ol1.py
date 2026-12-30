from g import *
J=json.load(open('/mnt/user-data/uploads/b823ac24-Obsidian_Lattice.json'));p=65539
def aff(P):
  b=(0,)
  for (x1,y1),(x2,y2) in itertools.combinations(P,2):
    if (x1-x2)%p:
      g_=(y1-y2)*pow(x1-x2,-1,p)%p;k=(y1-g_*x1)%p;b=max(b,(sum((g_*x+k-y)%p==0 for x,y in P),g_,k))
  return b
pw=lambda x,n:[pow(x,i,p) for i in range(n+1)];ev=lambda c,x:sum(v*pow(x,i,p) for i,v in enumerate(c))%p
def best(E,n,tr=3000):
  b=(0,)
  for _ in range(tr):
    z=msolve(*map(list,zip(*random.sample(E,n))),p)
    if z:b=max(b,(sum(ev(z,x)==y for x,y in [(a[1],c) for a,c in E]),z))
  return b
d=J['degree'];polys=[];random.seed(1)
for st in J['streams']:
  C=st['calibration'];T=aff([(c[0],c[1]) for c in C]);X=aff([(c[2],c[3]) for c in C]);print(T,X)
  inv=lambda v,m:(v-m[2])*pow(m[1],-1,p)%p
  W=[]
  for t,s_,r in st['samples']:
    U=inv(s_,X);Pr=inv(r,X);D=(U*U-4*Pr)%p;z=pow(D,(p+1)//4,p)
    if z*z%p==D:u=(U+z)*pow(2,-1,p)%p;W.append((inv(t,T),u,(U-u)%p))
  print('pairs',len(W))
  n,S=best([(pw(x,d),(u+v)%p) for x,u,v in W],d+1);good=[w for w in W if ev(S,w[0])==(w[1]+w[2])%p];bad=sorted(w[0] for w in W if w not in good);print('sum fit',n,len(W))
  P=msolve([pw(x,2*d) for x,_,_ in good],[u*v%p for _,u,v in good],p);print(all(ev(P,x)==u*v%p for x,u,v in good))
  Tq=psqrt([(sum(S[i]*S[k-i] for i in range(max(0,k-d),min(d,k)+1))-4*P[k])%p for k in range(2*d+1)],p);h=pow(2,-1,p)
  f=sorted([[(a+b)*h%p for a,b in zip(S,Tq)],[(a-b)*h%p for a,b in zip(S,Tq)]]);print(all({ev(f[0],x),ev(f[1],x)}=={u,v} for x,u,v in good),bad);polys.append(f)
json.dump(polys,open('/tmp/w/olpolys.json','w'))
co=[c for s in polys for f in s for c in f];raw=b''.join(struct.pack('>H',c) for c in co);print(len(raw),raw.hex())
for order in([c for s in polys for f in s for c in f],):
  b=raw;L=struct.unpack('>H',b[:2])[0];print(L,b[2:2+L],zlib.crc32(b[2:2+L])==struct.unpack('>I',b[2+L:6+L])[0] if L<len(b)-6 else 'len?')
