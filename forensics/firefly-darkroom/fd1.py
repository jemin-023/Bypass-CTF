import json,struct,numpy as np,itertools,hashlib,hmac,zlib
b=open('/tmp/fd/Firefly_Darkroom.bmp','rb').read()
off=struct.unpack('<I',b[10:14])[0];w,h=struct.unpack('<ii',b[18:26]);rs=(w*3+3)//4*4
img=np.zeros((abs(h),w,3),int)
for y in range(abs(h)):
  row=b[off+y*rs:off+y*rs+w*3];yy=abs(h)-1-y if h>0 else y
  img[yy]=np.frombuffer(row,np.uint8).reshape(w,3)[:,::-1]  # BGR->RGB
t=b[39798:];n=struct.unpack('<I',t[8:12])[0];J=json.loads(t[12:12+n]);ct=t[12+n:]
N=23;D=[lambda r,c:(r,c),lambda r,c:(c,N-1-r),lambda r,c:(N-1-r,N-1-c),lambda r,c:(N-1-c,r),lambda r,c:(r,N-1-c),lambda r,c:(N-1-r,c),lambda r,c:(c,r),lambda r,c:(N-1-c,N-1-r)]
bits='';
for P in J['panels']:
  k=P['panel'];ref=img[:,48*k:48*k+23];neg=img[:,48*k+25:48*k+48];A=P['anchors'];sol=None
  for di,f in enumerate(D):
    sh={((nr-f(r,c)[0])%N,(nc-f(r,c)[1])%N) for r,c,nr,nc in A}
    if len(sh)==1:sol=(di,sh.pop())
  di,(dr,dc)=sol;f=D[di]
  pos=lambda r,c:((f(r,c)[0]+dr)%N,(f(r,c)[1]+dc)%N)
  E=np.zeros((N,N,3),int);ch=None
  for perm in itertools.permutations(range(3)):
    os=[{(neg[pos(r,c)][perm[q]]-ref[r,c][q])%256 for r,c,_,_ in A} for q in range(3)]
    if all(len(o)==1 for o in os):ch=(perm,[o.pop() for o in os])
  perm,o=ch
  for r in range(N):
    for c in range(N):
      for q in range(3):E[r,c,q]=(neg[pos(r,c)][perm[q]]-o[q])%256
  for r,c in P['readout_positions']:
    d=(E[r,c,(r+c)%3]-ref[r,c,(r+c)%3]+128)%256-128;bits+='1' if d==1 else ('0' if d==-1 else '?')
print(bits.count('?'),len(bits))
tok=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).hex();print(tok)
a=J['archive'];key=hashlib.sha256(tok.encode()).digest();nn=bytes.fromhex(a['nonce']);st=b'';i=0
while len(st)<len(ct):st+=hmac.new(key,nn+struct.pack('>I',i),'sha256').digest();i+=1
o=zlib.decompress(bytes(x^y for x,y in zip(ct,st)));print(hashlib.sha256(o).hexdigest()==a['sha256'],len(o),o[:20])
open('/tmp/fd/l2.bmp','wb').write(o)
