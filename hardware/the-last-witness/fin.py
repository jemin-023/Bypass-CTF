import pickle,hashlib,struct
mem,R,pairs,h,bm,K=pickle.load(open('mem.pkl','rb'))
rom=open('rom2.bin','rb').read();perm=rom[0x16a0:0x16b0];S=rom[0x1700:0x1800]
assert sorted(S)==list(range(256))
inv=[S.index(i) for i in range(256)]
rol=lambda x,r=1:((x<<r)|(x>>(8-r)))&255
def crc8(d):
  c=0xa5
  for x in d:
    c^=x
    for _ in range(8):c=((c<<1)^7 if c&128 else c<<1)&255
  return c
def rec(m,s):return [m[s*16+perm[i]] for i in range(16)]
ok=lambda r:crc8(r[1:14]+[r[15]])==r[14]
# z = a ^ rol(b) from the reduced system
from solve import *
import t4
rol=lambda x,r=1:((x<<r)|(x>>(8-r)))&255
p=t4.p
def red0(vec):
  a=vec<<1
  while a>1:
    a^=p[a.bit_length()]
  return a
V=lambda a,b:1<<((a-0x3000)*8+b)
z=[sum(red0(V(a,b)^V(y,(b-1)&7))<<b for b in range(8)) for a,y in pairs]
print('z',[hex(x) for x in z],h.hex())
c={}
for i in(0,2,4):
  s=(pairs[i][0]-0x3000)//16;L=[]
  for x in range(256):
    for y in range(256):
      m={pairs[i][0]:z[i]^rol(x),pairs[i][1]:x,pairs[i+1][0]:z[i+1]^rol(y),pairs[i+1][1]:y}
      mm=mem[s*16:s*16+16]
      for k,v in m.items():mm[k-0x3000-s*16]=v
      if ok([mm[perm[j]] for j in range(16)]):
        w=lambda q:m[pairs[q][0]]|m[pairs[q][1]]<<8
        L.append((w(i),w(i+1),m))
  c[i]=L
print({k:len(v) for k,v in c.items()})
def fold(a,b,cc,d):
  s=a+b;lo=s&0xffff;c1=s>>16;t=cc+d+c1;c2=t>>16;t&=0xffff
  return (rol(lo>>8)^(lo&255), (((t>>8)^t)&15)+16*c1+32*c2)
sol=[]
for w0,w1,m0 in c[0]:
  for w2,w3,m1 in c[2]:
    if fold(w0,w3,w1,w2)!=(h[0],h[1]):continue
    for w4,w5,m2 in c[4]:
      if fold(w2,w5,w3,w4)==(h[2],h[3]) and fold(w4,w1,w5,w0)==(h[4],h[5]):sol.append({**m0,**m1,**m2})
print('solutions',len(sol))
for m in sol:
  M=list(mem)
  for k,v in m.items():M[k-0x3000]=v
  G={}
  for s in range(64):
    r=rec(M,s);
    if r[0]!=0x5c or not ok(r):print('bad slot',s,bytes(r).hex());continue
    G.setdefault(r[15],{})[r[1]|r[2]<<8]=r
  for g in G:print('gen',g,[hex(x) for x in sorted(G[g])])
  out=b''
  ser=sorted(G[0],key=lambda x:(x+0x8000)&0xffff)
  groups=[]
  for base in ser:
    if base&7 or not all((base+k)&0xffff in G[0] for k in range(8)):continue
    groups.append(hex(base));prev=[0]*8
    for k in range(8):
      r=G[0][(base+k)&0xffff];n=(base+k)&0xffff;assert r[3]==(k or 0x80)
      e=r[4:12];R4=0;adc=[]
      for ch in range(4):
        lo,hi=e[2*ch],e[2*ch+1]
        # e_lo = S[d_lo + sl + R4]; carry of the last ADD goes into the high byte
        idx=inv[lo];sm=(idx-R4)&255;cy=1 if sm+R4>255 else 0
        dl=(sm-(n&255))&255
        dh=((inv[hi]-R4-cy)&255)^lo^(n>>8)
        p0,p1=prev[2*ch],prev[2*ch+1]
        vl=(dl+p0)&255;bor=1 if vl<p0 else 0
        vh=(dh+p1+bor)&255
        prev[2*ch],prev[2*ch+1]=vl,vh;adc.append(vl|vh<<8);R4=(R4+0x11)&255
      t=r[12]|r[13]<<8
      print('%04x'%n,['%04x'%a for a in adc],t)
      out+=struct.pack('<6H',n,*adc,t)
  print(groups,len(out),hashlib.sha256(out).hexdigest())
