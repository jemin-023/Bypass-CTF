import sys,struct,numpy as np
from PIL import Image
D,S=sys.argv[1:3];X=[]
for i in(1,2,3):
  d=open(f"{D}/Transmission_0{i}.wav","rb").read();p=12
  while p<len(d):
    n=struct.unpack("<I",d[p+4:p+8])[0];print(i,d[p:p+4],n)
    if d[p:p+4]==b"data": x=np.frombuffer(d[p+8:p+8+n],"<i2").astype(float)
    p+=8+n+(n&1)
  X.append(x);u=x.astype(int)
  print(len(x),"rms",x.std().round(1),"max",abs(x).max(),"lsb",(u&1).mean().round(4),"head",u[:12],"tail",u[-6:],np.packbits(u[:320]&1).tobytes())
X=np.array(X);print("corr\n",np.corrcoef(X).round(4))
for a,b in((0,1),(0,2),(1,2)):
  n=2**19;c=np.fft.irfft(np.fft.rfft(X[a],n)*np.conj(np.fft.rfft(X[b],n)))/len(X[a])/X[a].std()/X[b].std()
  k=np.argsort(-abs(c))[:4];print("xcorr",a+1,b+1,[(int(j if j<n//2 else j-n),round(c[j],3)) for j in k])
def sp(x,N=512,h=160):
  o=[np.abs(np.fft.rfft(x[i:i+N]*np.hanning(N))) for i in range(0,len(x)-N,h)]
  m=20*np.log10(np.array(o).T[::-1]+1);l,u=np.percentile(m,[5,99.7]);return (np.clip((m-l)/(u-l),0,1)*255).astype("uint8")
def save(l,f): Image.fromarray(np.vstack([np.vstack([sp(x),np.full((4,sp(x).shape[1]),255,"uint8")]) for x in l])).save(f)
save(X,S+"/spec.png");save([X.sum(0),X[0]-X[1],X[1]-X[2]],S+"/mix.png")
