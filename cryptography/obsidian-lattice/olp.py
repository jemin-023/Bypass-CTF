import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
EN=json.load(open('/mnt/user-data/uploads/b823ac24-Obsidian_Lattice.json'))['archive']['entries']
def wop(n,prev):
  c=bytes.fromhex(EN[n-1]);k=hashlib.shake_256(b'OL'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
