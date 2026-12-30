import hashlib,zlib,struct,json,os
b=open('/tmp/d/arc.bin','rb').read();R=[];i=0
while i<len(b):
  n=struct.unpack('<I',b[i:i+4])[0];R.append(b[i+4:i+4+n]);i+=4+n
def op(seq,prev):
  c=R[seq-1];k=hashlib.shake_256(b'NR'+struct.pack('>I',seq)+prev.encode()).digest(len(c))
  p=zlib.decompress(bytes(x^y for x,y in zip(c,k)))
  if p[:4]!=b'NRC4':return p
  o=[];i=4
  while i<len(p):
    n=struct.unpack('<I',p[i:i+4])[0];o.append(json.loads(p[i+4:i+4+n]));i+=4+n
  return o
