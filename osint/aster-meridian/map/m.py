from PIL import Image;import numpy as np
im=np.array(Image.open('/mnt/user-data/uploads/31aaaf01-image.png').convert('RGB')).astype(int);print(im.shape)
from collections import Counter
c=Counter(map(tuple,im.reshape(-1,3)));print(c.most_common(14))
bg=np.array(c.most_common(1)[0][0])
for n,(y0,y1,x0,x1) in {'map':(80,1055,30,1005),'A':(105,400,1010,1301),'D':(430,720,1010,1301),'C':(105,400,1590,1880)}.items():
  s=(abs(im[y0:y1,x0:x1]-bg).sum(2)>30);ys=np.where(s.mean(1)>.5)[0];xs=np.where(s.mean(0)>.5)[0];print(n,ys[0]+y0,ys[-1]+y0,xs[0]+x0,xs[-1]+x0)
