import sqlite3,json,zlib,bz2,lzma,hashlib,itertools,collections,struct,random,sys
sys.path.insert(0,'/tmp/s')
from w_gf import mul,inv,gsolve
DB=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith('sqlite') else '/tmp/b/v2.sqlite'
c=sqlite3.connect(f'file:{DB}?mode=ro',uri=True)
CAT={o:(l,json.loads(cd)) for o,l,cd in c.execute("select * from catalog")}
def rows(o,all=False):
  R=c.execute("select slot,part,body,crc,aux from fragments where oid=? order by slot,part",(o,)).fetchall()
  return R if all else [r for r in R if zlib.crc32(r[2])==r[3]]
def valid(b):
  return len(b)>=192 and b[:4]==b'RBL7' and zlib.crc32(b[:188])==struct.unpack('>I',b[188:192])[0]
def bylabel(l):return next(o for o,(x,_) in CAT.items() if x==l)
