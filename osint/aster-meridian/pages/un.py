import hashlib,zlib,sys
def un(k,prev):  # k is 1-based seq
  b=open(f'/root/map/c{k-1:02d}.bin','rb').read();ct=b[4:]
  ks=hashlib.shake_256(b'AM'+b[:4]+prev.encode()).digest(len(ct))
  x=bytes(a^c for a,c in zip(ct,ks))
  try:return zlib.decompress(x).decode()
  except zlib.error:
    if k==61:return repr(x)
    return None
if __name__=='__main__':
  k=int(sys.argv[1]);r=un(k,sys.argv[2].replace('\\n','\n'))
  if r is None:print('FAIL')
  else:open(f'/root/map/p{k:02d}.html','w').write(r);print(len(r));print(r[:7000])
