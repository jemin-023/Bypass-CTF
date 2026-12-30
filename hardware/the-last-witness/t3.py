import t1
from t1 import *
cnt=collections.Counter((n,d[1]) for n in(1,2) for d in F0[n] if d[0] in(0x73,0xb6))
dup=[(n,d) for n in(1,2) for d in F0[n] if d[0] in(0x73,0xb6) and cnt[n,d[1]]>1]
print(len(dup),'dup frames')
for n in(1,2):F[n]=[d for d in F0[n] if d[0] in(0x4a,0xd2) or cnt[n,d[1]]==1]
base=dict(F)
def red(p,a):
  while a>1 and a.bit_length() in p:a^=p[a.bit_length()]
  return a
for c in range(6):
  rom=open(f'rom{c}.bin','rb').read()
  F.update(base);eq,bm,h,pairs,tb=build(rom);p,b=gauss(eq);ce=cons(rom,bm);p2,b2=gauss(eq+ce)
  print(c,len(eq),len(p),b,'with cons',len(p2),b2)
  if b==0 and b2==0:
    for n,d in dup:
      F[1]=[];F[2]=[];F[n]=[d]
      # need bm/h irrelevant
      e=build(rom)[0];r=[red(p2,a<<1|v) for a,v in e]
      print(n,hex(d[1]),'contradictions',r.count(1),'free',sum(x>1 for x in r))
