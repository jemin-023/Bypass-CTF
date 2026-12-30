import sys,numpy as np
from PIL import Image
S=sys.argv[1]
im=Image.open(S+"/joined.png");a=np.array(im).astype(int)
b=a&1
print(a[0,:12].tolist())
for r in range(3):
  print(r,''.join(map(str,b[r,:200,0])));print(' ',''.join(map(str,b[r,:200,1])));print(' ',''.join(map(str,b[r,:200,2])))
rg=(b[...,0]==b[...,1]);gb=(b[...,1]==b[...,2]);rb=(b[...,0]==b[...,2])
for n,x in(("rg",rg),("gb",gb),("rb",rb)):
  print(n,"rows0-9",x[:10].mean(1).round(2),"all",x.mean().round(3))
  print("  row0 chunks",x[0,:1344].reshape(-1,64).mean(1).round(2))
  print("  row1 chunks",x[1,:1344].reshape(-1,64).mean(1).round(2))
t=im.crop((0,210,700,400)).resize((2100,570),3);u=im.crop((690,210,1344,400)).resize((1962,570),3);v=im.crop((0,440,400,620)).resize((1200,540),3)
o=Image.new("RGB",(2100,1680));o.paste(t,(0,0));o.paste(u,(0,570));o.paste(v,(0,1140));o.save(S+"/birds.png")
