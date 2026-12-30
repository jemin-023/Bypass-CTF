import re
src=open('fin.py').read()
exec(src[:src.index("print('z'")])
import hashlib,struct,itertools
lam=lambda x,r=1:((x<<r)|(x>>(8-r)))&255
print('z',[hex(x) for x in z],h.hex())
def dec(r,prev):
  n=r[1]|r[2]<<8;e=r[4:12];R4=0;cur=[]
  for ch in range(4):
    lo,hi=e[2*ch],e[2*ch+1];sm=(inv[lo]-R4)&255;cy=sm+R4>255
    dl=(sm-(n&255))&255;dh=((inv[hi]-R4-cy)&255)^lo^(n>>8)
    vl=(dl+prev[2*ch])&255;b=dl+prev[2*ch]>255
    cur+=[vl,(dh+prev[2*ch+1]+b)&255];R4+=0x11
  good=crc8(r[1:4]+cur+r[12:14]+[r[15]])==r[14]
  return cur,good
def chain(M,verbose=0):
  A={};
  for s in range(64):
    r=rec(M,s)
    A[(r[1]|r[2]<<8)]=(s,r)
  st={};prev=None;last=None
  for n in sorted(A,key=lambda x:(x+0x8000)&0xffff):
    s,r=A[n]
    if n&7==0:prev=[0]*8
    if None in r: st[n]=(s,r,None,None,prev);prev=None;continue
    if prev is None: st[n]=(s,r,None,None,None);continue
    cur,g=dec(r,prev);st[n]=(s,r,cur,g,prev);prev=cur
  return st
st=chain(mem)
for n,(s,r,cur,g,_) in st.items():
  print('%04x'%n,'slot',s,'commit',hex(r[0]),'gen',r[15],'phase',r[3],'crc',g,cur and ['%5d'%(cur[2*i]|cur[2*i+1]<<8) for i in range(4)],r[12]|r[13]<<8)
c={}
for i in(0,2,4):
  s=(pairs[i][0]-0x3000)//16;L=[]
  n=next(n for n in st if st[n][0]==s);prev=st[n][4]
  for x in range(256):
    for y in range(256):
      m={pairs[i][0]:z[i]^lam(x),pairs[i][1]:x,pairs[i+1][0]:z[i+1]^lam(y),pairs[i+1][1]:y}
      mm=mem[s*16:s*16+16]
      for k,v in m.items():mm[k-0x3000-s*16]=v
      if dec([mm[perm[j]] for j in range(16)],prev)[1]:
        w=lambda q:m[pairs[q][0]]|m[pairs[q][1]]<<8
        L.append((w(i),w(i+1),m))
  c[i]=L
print({k:len(v) for k,v in c.items()})
def fold(a,b,cc,d):
  s=a+b;lo=s&0xffff;c1=s>>16;t=cc+d+c1;c2=t>>16;t&=0xffff
  return (lam(lo>>8)^(lo&255), (((t>>8)^t)&15)+16*c1+32*c2)
h=bytes.fromhex('f614a82be03d')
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
  st=chain(M);out=b'';gs=[]
  for base in sorted((n for n in st if n&7==0),key=lambda x:(x+0x8000)&0xffff):
    q=[st.get((base+k)&0xffff) for k in range(8)]
    if not all(t and t[3] and t[1][0]==0x5c and t[1][15]==0 for t in q):continue
    gs.append('%04x'%base)
    for k,t in enumerate(q):out+=struct.pack('<H',(base+k)&0xffff)+bytes(t[2])+bytes(t[1][12:14])
  print(gs,len(out),hashlib.sha256(out).hexdigest())
  for i in range(0,len(out),12):print(struct.unpack('<6H',out[i:i+12]))
