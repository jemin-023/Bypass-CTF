import sys,re,wave,numpy as np
from PIL import Image,ImageFilter
D,S=sys.argv[1:3]
im=Image.open(S+"/text.png").filter(ImageFilter.GaussianBlur(3));a=np.array(im)/255.
p=115.4;x0=30
G=[]
for r,(y0,y1,n) in enumerate(((130,410,16),(447,700,11))):
  for i in range(n):
    c=a[y0:y0+253,int(x0+i*p):int(x0+i*p)+118]; G.append((f"{r+1}.{i+1}",(c>.45).astype(float)))
guess="BYPASSCTFYOUCANTRUSTSPECTRO"
print(len(G),len(guess))
def iou(u,v):
  return max((np.roll(u,(dy,dx),(0,1))*v).sum()/np.maximum(np.roll(u,(dy,dx),(0,1)),v).sum() for dy in range(-8,9,2) for dx in range(-8,9,2))
for i in range(27):
  s=sorted(((iou(G[i][1],G[j][1]),j) for j in range(27) if j!=i),reverse=True)[:3]
  print(G[i][0],guess[i],[(G[j][0],guess[j],round(float(v),2)) for v,j in s])
pick=[8,16,25,1,9,14,10,26,22]
o=np.hstack([np.pad(G[i][1],6) for i in pick]);Image.fromarray((o*255).astype("uint8")).resize((o.shape[1]*3//2,o.shape[0]*3//2)).save(S+"/cmp.png")
x=np.concatenate([np.frombuffer(wave.open(f"{D}/Transmission_0{i}.wav").readframes(10**7),"<i2") for i in(1,2,3)])
for off in range(8):
  for o in("big","little"):
    for m in re.finditer(rb"(?i)bypass|ctf\{|[ -~]{14,}",np.packbits(x[off:]&1,bitorder=o).tobytes()): print("lsb",off,o,m.group()[:60])
for i in(1,2,3):
  d=open(f"{D}/Transmission_0{i}.wav","rb").read();print(i,"trailing bytes",len(d)-44-467040)
