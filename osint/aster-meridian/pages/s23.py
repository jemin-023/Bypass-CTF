from lib import *;import zlib,itertools
A=load(23);fs=A[0][1];cd=fs['card.json'];fr=[]
for n,b in fs.items():
  if not n.endswith('.dat'):continue
  pos=0
  while pos+14<=len(b):
    seq=int.from_bytes(b[pos:pos+2],'big');par=int.from_bytes(b[pos+2:pos+6],'big');ln=int.from_bytes(b[pos+6:pos+8],'big');crc=int.from_bytes(b[pos+8:pos+12],'big')
    pay=b[pos+12:pos+12+ln];key=(par^seq*41)&255;out=[];prev=0
    for c in pay:v=c^prev^key;out.append(v);prev=v
    out=bytes(out)
    if len(pay)==ln and zlib.crc32(out)==crc:fr.append((seq,par,crc,out))
    pos+=12+ln if len(pay)==ln else len(b)
print(len(fr),[(f[0],len(f[3])) for f in fr])
data=b'';par=0;s=0
while True:
  c=[f for f in fr if f[0]==s and f[1]==par]
  if not c:break
  f=c[0];data+=f[3];par=f[2];s+=1
print(s,par==cd['terminal_crc'],hashlib.sha256(data[:cd['size']]).hexdigest()==cd['archive_sha256'],len(data))
a1=data[256:304].decode();print(a1)
fs=A[1][1];cd=fs['card.json']
pl={}
for k in range(8):
  b=fs['planes/%d.rle'%k];bits=[]
  for i in range(0,len(b),5):bits+= [b[i]]*int.from_bytes(b[i+1:i+5],'little')
  pl[k]=bits
print({k:len(v) for k,v in pl.items()})
perm=[];mask=0
for j in range(8):
  bst=max((sum(((x>>i)^(y>>j)^m)&1==0 for x,y in cd['samples']),i,m) for i in range(8) for m in(0,1))
  perm.append(bst[1]);mask|=bst[2]<<j
print(perm,mask)
for order in(0,1):
  out=bytearray()
  for t in range(cd['size']):
    v=0
    for j in range(8):
      e=pl[j if order==0 else 7-j][t];v|=(e^(mask>>j&1))<<perm[j]
    out.append(v)
  if hashlib.sha256(bytes(out)).hexdigest()==cd['archive_sha256']:a2=out[256:304].decode();print(order,a2)
save(23,[a1,a2])
