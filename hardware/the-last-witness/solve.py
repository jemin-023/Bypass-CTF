from dec import *
F={};K={}
for n in(1,2):
  tr,g,bad,nu=run(n)
  K[n]=[int(''.join(map(str,b[9:17])),2) for t,b in tr if int(''.join(map(str,b[:8])),2)==0x43]
  F[n]=g
  assert len(K[n])==8
rol=lambda x,r:((x<<r)|(x>>(8-r)))&255 if r else x
def build(rom,verbose=0):
  tb=[rom[0x2240+2*i]|rom[0x2241+2*i]<<8 for i in range(6)]
  w=[rom[0x2200+2*i]|rom[0x2201+2*i]<<8 for i in range(12)]
  pairs=[(w[2*i],w[2*i+1]) for i in range(6)]
  pm={}
  for p in pairs: pm[p[0]]=p;pm[p[1]]=p
  if verbose:print([hex(x) for x in tb],[(hex(a),hex(b)) for a,b in pairs])
  eq=[]
  V=lambda a,b:1<<((a-0x3000)*8+b)
  def rd(m,a):
    if a in tb[3*(m-1):3*m]: return [0]*8
    if a in pm:
      x,y=pm[a]
      return [V(x,b)^V(y,(b-1)&7) for b in range(8)]
    return [V(a,b) for b in range(8)]
  bmap=None;hsh=[]
  for m in(1,2):
    k=K[m]
    for d in F[m]:
      if d[0]==0x4a and d[1]==0xff:bmap=d[3:11];continue
      if d[0]==0xd2 and d[1]==0xfe:hsh=d[3:9];continue
      assert d[0]=={1:0x73,2:0xb6}[m] and d[2]==8,d
      n=d[1];p={1:0x2000,2:0x2090}[m]
      for j in range(8):
        acc=[0]*8
        for t in range(3):
          mu,ad,k1,k2,off,r=rom[p:p+6];p+=6
          x=((n*mu+ad)&255)^k[k1];y=k[k2];x=(x+((y<<4|y>>4)&255))&0x7f
          a=0x3000+x*8+off
          v=rd(m,a);r=(r+n)&7
          for b in range(8):acc[(b+r)&7]^=v[b]
        for b in range(8):eq.append((acc[b],d[3+j]>>b&1))
  return eq,bmap,hsh,pairs,tb
def gauss(eq):
  piv={};bad=0
  for a,v in eq:
    a=a<<1|v
    while a>1:
      h=a.bit_length()
      if h in piv:a^=piv[h]
      else:piv[h]=a;break
    if a==1:bad+=1
  return piv,bad
if __name__=='__main__':
  print(K)
  for c in range(6):
    rom=open(f'rom{c}.bin','rb').read()
    try:
      eq,bm,h,pairs,tb=build(rom,1)
      p,bad=gauss(eq);print(c,hex(rom[0x16a0]),len(eq),len(p),bad)
    except Exception as e:print(c,repr(e))
