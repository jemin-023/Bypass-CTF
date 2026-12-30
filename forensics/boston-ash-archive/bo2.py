import sys;sys.path.insert(0,'/tmp/s')
import sqlite3,json,hashlib,zlib,itertools,collections
def jrn(path):
  c=sqlite3.connect(f'file:{path}?mode=ro',uri=True);v=json.loads(c.execute("select value from configuration").fetchone()[0]);m=v['modulus']
  AP=c.execute("select logical,physical from calibration").fetchall();b=(0,)
  for (s1,t1),(s2,t2) in itertools.combinations(AP,2):
    if (s1-s2)%m:
      a=(t1-t2)*pow(s1-s2,-1,m)%m;bb=(t1-a*s1)%m;b=max(b,(sum((a*s+bb-t)%m==0 for s,t in AP),a,bb))
  _,a,bb=b;ia=pow(a,-1,m);print('addr',b[0],len(AP))
  E={p:e for p,e in c.execute("select physical,expected from page_map")}
  J=collections.defaultdict(list)
  for p,r,par,res,pay,crc in c.execute("select * from journal"):
    if zlib.crc32(pay)==crc:J[p].append((r,par,res,pay))
  P={}
  for p,exp in E.items():
    pages={bytes(12):bytes(v['page_bytes'])}
    for r,par,res,pay in sorted(J[p]):
      if par in pages:
        pg=pay if r==0 else bytes(x^y for x,y in zip(pay,pages[par]))
        d=hashlib.sha256(pg).digest()[:12]
        if d==res:pages[d]=pg
    if exp not in pages:print('MISS',p);return
    P[(p-bb)*ia%m]=pages[exp]
  data=b''.join(P[k] for k in sorted(P))[:v['length']];o=zlib.decompress(data)
  print('ok',hashlib.sha256(o).hexdigest()==v['volume_sha256'],len(o),o[:20]);return o
o=jrn(sys.argv[1]);open(sys.argv[2],'wb').write(o)
