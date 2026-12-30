import sys,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3)
h=np.bincount(a.ravel(),minlength=256);g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
print(len(g))
for c,ix in g.items():print(c,[(i,int(h[i])) for i in ix])
# scale check
for k in(2,3,4):
    b=a[:2304//k*k,:2304//k*k];print('scale',k,(b==np.repeat(np.repeat(b[::k,::k],k,0),k,1)).mean())
rgb=p[a];
for k in(2,3,4):print('rgbscale',k,(rgb==np.repeat(np.repeat(rgb[::k,::k],k,0),k,1)).all(2).mean())
print(a[:6,:24])
