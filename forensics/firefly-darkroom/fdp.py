import struct,hashlib,zlib
_b=open('/tmp/fd/l2.bmp','rb').read();_t=_b[54+98304:];assert _t[:4]==b'BMF3'
_n=struct.unpack('>I',_t[4:8])[0];_i=8+_n;EN={};_k=1
while _i<len(_t):
  _m=struct.unpack('>I',_t[_i:_i+4])[0];EN[_k]=_t[_i+4:_i+4+_m];_i+=4+_m;_k+=1
def wop(n,prev):
  c=EN[n];k=hashlib.shake_256(b'SN'+struct.pack('>I',n)+prev.encode()).digest(len(c));return zlib.decompress(bytes(x^y for x,y in zip(c,k)))
