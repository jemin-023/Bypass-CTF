from PIL import Image;import numpy as np
from collections import Counter,defaultdict
im=np.array(Image.open('/mnt/user-data/uploads/31aaaf01-image.png').convert('RGB')).astype(int)
pal=np.array([(189,199,220),(218,201,160),(180,202,172),(158,190,200),(155,188,167),(218,175,155),(171,165,190)])
def col(b):
  q=(b.reshape(-1,1,3)==pal[None]).all(2).sum(0);return int(q.argmax()),q.max()
M=np.array([[col(im[90+10*r:100+10*r,35+10*c:45+10*c])[0] for c in range(96)] for r in range(96)])
G=[[(im[90+10*r:100+10*r,35+10*c:45+10*c].sum(2)<200).tobytes() for c in range(96)] for r in range(96)]
print('glyphs',Counter(g for r in G for g in r).__len__())
P={};L={}
for k,(x,y) in dict(A=(1020,112),B=(1308,112),C=(1596,112),D=(1020,438),E=(1308,438),F=(1596,438)).items():
  P[k]=np.array([[col(im[y+25*r:y+25*r+25,x+25*c:x+25*c+25])[0] for c in range(11)] for r in range(11)])
  L[k]=[(r,c) for r in range(11) for c in range(11) if (im[y+25*r:y+25*r+25,x+25*c:x+25*c+25]==(251,248,235)).all(2).sum()>20]
  print(k,len(L[k]),L[k])
def syms(p):
  for f in(0,1):
    for t in range(4):yield f,t,np.rot90(p[:,::-1] if f else p,t)
for k in P:
  res=[]
  for f,t,q in syms(P[k]):
    for r in range(86):
      for c in range(86):
        w=M[r:r+11,c:c+11];s=(w==q).sum()
        # palette-permuted score
        h=np.zeros((7,7),int);np.add.at(h,(q,w),1);res.append((s,h.max(1).sum(),f,t,r,c))
  print(k,sorted(res)[::-1][:4],sorted(res,key=lambda x:-x[1])[:3])
print('=====')
import itertools,base64
S={k:int(v) for k,v in (x.split(':') for x in 'CD:1901 BF:784 BC:196 BE:980 AD:3136 AF:6664 BD:1960 DE:4900 AE:3332 DF:5096 AC:4900 AB:3528 CF:980 EF:980 CE:1960'.split())}
cand={};ori={}
for k in P:
  cand[k]=[]
  for f,t,q in syms(P[k]):
    for r in range(86):
      for c in range(86):
        if (M[r:r+11,c:c+11]==q).sum()>110:cand[k].append((r,c));ori[k]=(f,t)
R=[]
for a in itertools.product(*[cand[k] for k in 'ABCDEF']):
  p=dict(zip('ABCDEF',a));bad=[e for e in S if (p[e[0]][0]-p[e[1]][0])**2+(p[e[0]][1]-p[e[1]][1])**2!=S[e]];R.append((len(bad),bad,p))
R.sort(key=lambda x:x[0]);print(R[:3]);p=R[0][2]
gl=sorted({g for r in G for g in r})
for i in range(0,32,8):
  A=[np.frombuffer(g,bool).reshape(10,10) for g in gl[i:i+8]];print('glyphs',i)
  for y in range(10):print('  '.join(''.join('#' if v else '.' for v in a[y]) for a in A))
N=dict(A='04 12 16 08 07 15 11 06 13 01 10 02 05 14 09 03',B='12 09 02 05 11 07 10 08 06 14 04 01 03 16 13 15',C='12 13 06 15 08 05 02 07 09 10 01 14 04 11 03',D='10 06 12 09 05 14 01 08 03 15 07 04 02 13 11',E='13 14 07 08 05 03 09 15 01 12 06 04 02 10 11',F='13 12 03 14 06 04 08 11 09 07 01 15 02 10 05')
out=[]
for k in 'ABCDEF':
  f,t=ori[k];n=[int(x) for x in N[k].split()];assert sorted(n)==list(range(1,len(L[k])+1))
  Z=np.zeros((11,11),int)
  for (r,c),v in zip(L[k],n):Z[r,c]=v
  Z=np.rot90(Z[:,::-1] if f else Z,t)
  for v in range(1,len(n)+1):
    r,c=map(int,np.argwhere(Z==v)[0]);out.append(gl.index(G[p[k][0]+r][p[k][1]+c]))
import pickle;pickle.dump(out,open('out.pkl','wb'));print(out)
print('row0',[gl.index(g) for g in G[0]])
print('#####')
m='J462CGOQASLYXVUWHKNM3DPBR7ZTI5FE'
T=[[m[gl.index(g)] for g in r] for r in G]
segs={}
for k in 'ABCDEF':
  f,t=ori[k];n=[int(x) for x in N[k].split()];Z=np.zeros((11,11),int)
  for (r,c),v in zip(L[k],n):Z[r,c]=v
  Z=np.rot90(Z[:,::-1] if f else Z,t);q=np.rot90(P[k][:,::-1] if f else P[k],t)
  segs[k]=[]
  for pos in cand[k]:
    s=''.join(T[pos[0]+int(np.argwhere(Z==v)[0][0])][pos[1]+int(np.argwhere(Z==v)[0][1])] for v in range(1,len(n)+1))
    w=M[pos[0]:pos[0]+11,pos[1]:pos[1]+11]
    mis=[(int(r),int(c),int(q[r,c]),int(w[r,c]),T[pos[0]+r][pos[1]+c],int(Z[r,c])) for r,c in np.argwhere(q!=w)]
    segs[k].append((pos,s));print(k,(f,t),pos,s,mis)
for x in itertools.product(*segs.values()):
  s=''.join(y[1] for y in x);b=base64.b32decode(s+'='*(-len(s)%8))
  if all(32<=c<127 for c in b):
    p=dict(zip('ABCDEF',[y[0] for y in x]));bad=[e for e in S if (p[e[0]][0]-p[e[1]][0])**2+(p[e[0]][1]-p[e[1]][1])**2!=S[e]]
    print(b,len(bad),bad,list(p.values()))
txt=[''.join(r) for r in T]
import re
for nm,tt in (('rows',txt),('cols',[''.join(c) for c in zip(*T)])):
  for a in tt:
    for mm in ('BYPASS','DISPATCH','IJMVA','FLAG','FIREFLY'):
      if mm in a or mm in a[::-1]:print(nm,mm,a)
