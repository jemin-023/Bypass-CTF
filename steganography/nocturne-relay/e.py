import sys,re,zlib,struct
src=open('c.py').read().replace("print(","(lambda *a:None)(")
src=src.split("for nm,x in")[0]+"R={}\nfor nm,x in"+src.split("for nm,x in")[1].replace("(lambda *a:None)(nm,len(o)","R[nm]=o;(lambda *a:None)(nm,len(o)")
exec(src)
o=R['S'];s=''.join(z[0]*(2 if z[2]>20 else 1) for z in o)
mp={c:i for i,c in enumerate(s[:16])};h=''.join('%X'%mp[c] for c in s)
print(len(h));P=re.split('DABCA1',h[16:]);
out={}
for p in P[1:]:
  n=''.join(f'{int(c,16):04b}' for c in p[3:]);print(p[:3],len(p)-3)
  for L in(int(p[:3],16),):
    N=2*L*7
    if len(n)<N:continue
    b=n[:N];w=[b[i::2*L] for i in range(2*L)]
    w2=[b[i*7:i*7+7] for i in range(2*L)]
    for ww in(w,w2):
     v=''
     for c in ww:
      c=[int(z) for z in c];y=0
      for i in range(7):
        if c[i]:y^=i+1
      if y:c[y-1]^=1
      v+='%X'%(c[2]*8+c[4]*4+c[5]*2+c[6])
     r=bytes.fromhex(v)
     if r[:2]==b'NR':
       ok=zlib.crc32(r[:-4])==struct.unpack('>I',r[-4:])[0];print(L,r,ok);out.setdefault(r[2],[]).append(r[9:9+r[8]])
import itertools
C=[b"".join(c) for c in itertools.product(*[out[k] for k in sorted(out)])]
z=[c for c in C if zlib.crc32(c)==0x3ce58395][0]
z=zlib.decompress(z);print(z);open('/tmp/d/dispatch','wb').write(z)
b=open('/tmp/d/arc.bin','rb').read();n=struct.unpack('<I',b[:4])[0];print(n);j=0;i=0;L=[]
while i+4<=len(b):
  n=struct.unpack('<I',b[i:i+4])[0]
  if n==0 or i+4+n>len(b):print('stop',i,n);break
  L.append(n);i+=4+n
print(len(L),L,i,len(b))
