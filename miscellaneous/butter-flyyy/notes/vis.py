import sys,numpy as np
from PIL import Image,ImageFilter
S=sys.argv[1];im=Image.open(S+"/joined.png");a=np.array(im).astype(float)
def bl(x,r):
  k=2*r+1;c=np.cumsum(np.cumsum(np.pad(x,((r+1,r),(r+1,r)),mode="edge"),0),1);return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/k/k
def n(x,p=1):
  l,h=np.percentile(x,[p,100-p]);return (np.clip((x-l)/(h-l+1e-9),0,1)*255).astype('uint8')
lsb=[n(bl(((a[...,c].astype(int)&1)*255.),5)) for c in range(3)]
g=a.mean(2);res=n(bl(g-bl(g,8),1))
rg=n(bl(a[...,0]-a[...,1],1));gb=n(bl(a[...,2]-a[...,1],1))
Image.fromarray(np.vstack([np.hstack([lsb[0],lsb[1]]),np.hstack([lsb[2],res]),np.hstack([rg,gb])])).save(S+"/vis.png")
