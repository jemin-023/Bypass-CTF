import sys,struct,numpy as np
d=open(sys.argv[1],'rb').read()
a=np.frombuffer(d[308:308+1686780],'<i2').reshape(-1,2).astype(float)
print(a.shape,np.abs(a).max(0),np.abs(a[:,0]-a[:,1]).max())
n=np.frombuffer(d[1687602:],'<u2')&15
n=n.astype(np.uint8);b=bytes((n[0::2]<<4)|n[1::2]);open('/tmp/d/arc.bin','wb').write(b);print(len(b),struct.unpack('<I',b[:4]),b[:32].hex())
for nm,x in(('L',a[:,0]),('R',a[:,1])):
  e=np.array([np.sqrt((x[i:i+80]**2).mean()) for i in range(0,len(x),80)])
  print(nm,e[:150].astype(int).tolist(), e[::50].astype(int).tolist())
F=[697,770,852,941,1209,1336,1477,1633]
x=a.mean(1);W=240
for i in range(0,16000,120):
  s=x[i:i+W]*np.hanning(W);t=np.arange(W)/8000
  p=np.array([abs((s*np.exp(-2j*np.pi*f*t)).sum()) for f in F]);print(i,(p/1000).astype(int).tolist(),"123A456B789C*0#D"[p[:4].argmax()*4+p[4:].argmax()])
