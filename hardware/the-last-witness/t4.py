from t3 import *
print('-----')
rom=open('rom2.bin','rb').read()
F.update(base);eq,bm,h,pairs,tb=build(rom);p,_=gauss(eq)
good=[]
for n,d in dup:
  F[1]=[];F[2]=[];F[n]=[d];e=build(rom)[0]
  bad=sum(red(p,a<<1|v)==1 for a,v in e);print(n,hex(d[1]),bad)
  if bad==0:good+=e
p,b=gauss(eq+good);print('rank',len(p),b)
# which byte positions undetermined
# full reduce
piv=p
def full(p):
  R={}
  for h in sorted(p):
    a=p[h]
    for g in list(R):
      if g!=h and a>>(g-1)&1:a^=R[g]
    R[h]=a
  return R
R=full(p)
und={}
for h,a in R.items():
  if (a>>1).bit_count()!=1:und[h-2]=a
free=set(range(8192))-{h-2 for h in R}
ub=sorted({x//8 for x in free}|{h//8 for h in und})
print('undetermined bytes',[hex(0x3000+x) for x in ub],len(free))
print('pairs',[(hex(a),hex(b)) for a,b in pairs])
mem=[None]*1024
for x in range(1024):
  if x not in ub:mem[x]=sum((R[x*8+b+2]&1)<<b for b in range(8))
import pickle;pickle.dump((mem,R,pairs,h if 0 else bytes(build(rom)[2]),bytes(bm),K),open('mem.pkl','wb'))
perm=rom[0x16a0:0x16b0]
for s in range(64):
  r=[mem[s*16+perm[i]] for i in range(16)]
  print(s,bm[s//8]>>(7-s%8)&1,' '.join('??' if v is None else '%02x'%v for v in r))
