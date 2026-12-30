import hashlib,zlib,base64,struct,json
lines=open('/tmp/sl/out/inner.txt').read().split('\n')[1:]
R={int(l.split('|')[0]):base64.b85decode(l.split('|',1)[1]) for l in lines if l.strip()}
def dec(seq,prev):
  ct=R[seq];ks=hashlib.shake_256(b'WS'+struct.pack('>I',seq)+prev.encode()).digest(len(ct))
  return zlib.decompress(bytes(a^b for a,b in zip(ct,ks)))
