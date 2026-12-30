import sys,numpy as np
from PIL import Image
d,out=sys.argv[1:3]
a=np.hstack([np.array(Image.open(f"{d}/{n}.png").convert("RGB")) for n in "i am a good boy".split()])
Image.fromarray(a).save(out+"/joined.png")
print(a.shape)
rows=[np.hstack([((a[...,c]>>b)&1)*255 for c in range(3)]) for b in range(3)]
Image.fromarray(np.vstack(rows).astype('uint8')).save(out+"/planes.png")
b=a&1
for nm,x in (("rowRGB",b.reshape(-1)),("colRGB",b.transpose(1,0,2).reshape(-1)),*((f"row{'RGB'[c]}",b[...,c].reshape(-1)) for c in range(3)),*((f"col{'RGB'[c]}",b[...,c].T.reshape(-1)) for c in range(3))):
  for o in("big","little"): print(nm,o,np.packbits(x,bitorder=o)[:48].tobytes())
print(b.mean((0,1)))
