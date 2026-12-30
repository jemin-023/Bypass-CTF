import solve
from solve import *
F0=dict(F)
V=lambda a,b:1<<((a-0x3000)*8+b)
def cons(rom,bm):
  perm=rom[0x16a0:0x16b0];eq=[]
  bits=[bm[i//8]>>(7-i%8)&1 for i in range(64)]
  inv=pow(29,-1,64)
  for s in range(64):
    if not bits[s]:continue
    for b in range(8):eq.append((V(0x3000+s*16+perm[0],b),0x5c>>b&1))
    lo=(s-19)*inv%64
    for b in range(6):eq.append((V(0x3000+s*16+perm[1],b),lo>>b&1))
    ph=(lo&7) or 0x80
    for b in range(8):eq.append((V(0x3000+s*16+perm[3],b),ph>>b&1))
    # crc8 poly7 init a5 over 31..3d,3f
    st=[(0,0xa5>>b&1) for b in range(8)]
    for q in list(range(1,14))+[15]:
      a=0x3000+s*16+perm[q]
      st=[(st[b][0]^V(a,b),st[b][1]) for b in range(8)]
      for _ in range(8):
        c=st[7];st=[(0,0)]+st[:7]
        for b in range(3):st[b]=(st[b][0]^c[0],st[b][1]^c[1])
    for b in range(8):eq.append((st[b][0]^V(0x3000+s*16+perm[14],b),st[b][1]))
  return eq
if __name__=='__main__':
  for c in range(6):
    rom=open(f'rom{c}.bin','rb').read()
    for ms in((1,),(2,)):
      for n in(1,2):F[n]=[d for d in F0[n] if n in ms or d[0] in(0x4a,0xd2)]
      eq,bm,h,_,_=build(rom);p,b=gauss(eq);ce=cons(rom,bm);p2,b2=gauss(ce+eq)
      print(c,ms,len(eq),len(p),b,len(ce),len(p2),b2)
