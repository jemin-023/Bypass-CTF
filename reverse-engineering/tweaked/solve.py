# Static only: the binary is never executed.
# Usage: python3 -I solve.py /home/Jemin/bench/wave4/tweaked
import sys
d=open(sys.argv[1],'rb').read()
def g(o,n,k): return [b^k for b in d[o:o+n]]
for k in (0x3c,0xc3):
  S=g(0x21e0,256,k);K1=g(0x21a0,50,k);K2=g(0x2160,50,k);R=g(0x2120,50,k);T=g(0x20e0,50,k)
  inv={}
  for i,v in enumerate(S): inv.setdefault(v,i)
  out=''
  for i in range(50):
    x=T[i]^K2[i]; r=R[i]&7; x=((x>>r)|(x<<(8-r)))&0xff; x=(x-K1[i])&0xff
    out+=chr(inv.get(x,63))
  print(hex(k),len(set(S)),out)
