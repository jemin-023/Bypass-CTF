import sys;sys.path.insert(0,'/tmp/s')
from g import *
import sqlite3
BC=sqlite3.connect('file:/tmp/b/ev.sqlite?mode=ro',uri=True)
BA=collections.defaultdict(dict)
for s,p,t,pay,crc in BC.execute("select * from archive"):
  if zlib.crc32(pay)==crc:BA[s][p]=pay
def bent(n):return b''.join(BA[n][k] for k in sorted(BA[n]))
def plr(b):
  assert b[:4]==b'PLR4';hl,fc=struct.unpack('>II',b[4:12]);h=json.loads(b[12:12+hl]);i=12+hl;F={}
  for _ in range(fc):
    nl,sz=struct.unpack('>HI',b[i:i+6]);i+=6;nm=b[i:i+nl].decode();i+=nl;F[nm]=b[i:i+sz];i+=sz
  return h,F
def wop(n,prev):
  c=bent(n);k=hashlib.shake_256(b'BI'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
def plrs(b):
  R=[];i=0
  while i<len(b):
    if i==0:assert b[:4]==b'PLR4';i=4
    hl,fc=struct.unpack('>II',b[i:i+8]);h=json.loads(b[i+8:i+8+hl]);i+=8+hl;F={}
    for _ in range(fc):
      nl,sz=struct.unpack('>HI',b[i:i+6]);i+=6;nm=b[i:i+nl].decode();i+=nl;F[nm]=b[i:i+sz];i+=sz
    R.append((h,F))
  return R
