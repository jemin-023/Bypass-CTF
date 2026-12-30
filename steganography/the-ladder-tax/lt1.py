import struct,zlib,numpy as np,collections,pickle
b=open('/tmp/lt/The_Ladder_Tax.png','rb').read();i=8;fr=[];cur=None;idat=b''
while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0];t=b[i+4:i+8];d=b[i+8:i+8+n]
  if t==b'fcTL':cur=dict(zip('seq w h x y dn dd dp bl'.split(),struct.unpack('>IIIIIHHBB',d[:26])));cur['data']=b'';fr.append(cur)
  elif t==b'IDAT':fr[-1]['data']+=d
  elif t==b'fdAT':fr[-1]['data']+=d[4:]
  i+=12+n
for f in fr:
  raw=zlib.decompress(f['data']);st=f['w']*3+1;f['filt']=[raw[k*st] for k in range(f['h'])];f['raw']=raw
pickle.dump(fr,open('/tmp/lt/fr.pkl','wb'))
base=''.join(map(str,fr[0]['filt']))
big=sorted(fr[1:9],key=lambda f:f['dn'])
dig=base+''.join(''.join(map(str,f['filt'])) for f in big)
print(len(dig),set(dig))
cnt=int(dig[:4],5);print('anchors',cnt)
A=[]
for k in range(cnt):
  v=int(dig[4+8*k:12+8*k],5);A.append((v//64//43,v//64%43,v%64))
print(A)
pickle.dump(A,open('/tmp/lt/anch.pkl','wb'))
