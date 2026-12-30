import struct,hashlib,zlib
_b=open('/tmp/swz/Sable_Waypoint.png','rb').read();EN={};_i=8
while _i<len(_b):
  _n=struct.unpack('>I',_b[_i:_i+4])[0];_t=_b[_i+4:_i+8]
  if _t==b'aSTr':d=_b[_i+8:_i+8+_n];EN[struct.unpack('>I',d[:4])[0]]=d[4:]
  _i+=12+_n
def wop(n,prev):
  c=EN[n];k=hashlib.shake_256(b'SW'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
