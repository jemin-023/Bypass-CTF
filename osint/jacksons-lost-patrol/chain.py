import struct,zlib,hashlib,sys,json
d=open('out/recovered.png','rb').read();i=8;_AR={}
while i<len(d):
    n=struct.unpack('>I',d[i:i+4])[0];t=d[i+4:i+8]
    if t==b'aSTr': _AR[struct.unpack('>I',d[i+8:i+12])[0]]=d[i+12:i+8+n]
    i+=12+n
def dec(k,prev):
    ct=_AR[k];s=hashlib.shake_256(b'BT'+struct.pack('>I',k)+prev.encode()).digest(len(ct))
    return zlib.decompress(bytes(x^y for x,y in zip(ct,s))).decode()
