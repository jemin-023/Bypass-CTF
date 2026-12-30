import sys,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3);O=sys.argv[2]
g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
rk=np.zeros(256,int);dom=np.zeros(256,bool);h=np.bincount(a.ravel(),minlength=256)
for ix in g.values():
    for r,i in enumerate(ix):rk[i]=r
    dom[max(ix,key=lambda i:h[i])]=1
R=rk[a];N=~dom[a]
Image.fromarray((R*85).astype('uint8')).save(O+'/rank.png');Image.fromarray((N*255).astype('uint8')).save(O+'/nondom.png')
print('dom ranks',Counter(int(rk[i]) for i in range(256) if dom[i]))
d=N.reshape(36,64,36,64).mean((1,3));np.set_printoptions(linewidth=250,precision=2)
print((d*100).astype(int))
b=R[::2,::2];print('rank 2x2 const',(R==np.repeat(np.repeat(b,2,0),2,1)).mean())
