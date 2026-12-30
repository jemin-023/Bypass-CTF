import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
import base64
LN=open('/mnt/user-data/uploads/64cf7aab-Winter_Protocol.txt').read().split('\n');HD=json.loads(LN[0]);C={int(l.split('|',1)[0]):l.split('|',1)[1] for l in LN[1:] if '|' in l}
def wop(n,prev):
  for dec in (base64.b85decode,base64.a85decode):
    try:c=dec(C[n])
    except ValueError:continue
    k=hashlib.shake_256(b'WP'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
