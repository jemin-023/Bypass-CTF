import numpy as np
rec=np.load('p3_recording.npy').astype(float);fs=8000
nom=np.array([375,450,600,825,1125,1350,1425,1500,1725,1875,1950,2250]);act=nom/0.975
W=48
t=np.arange(len(rec))
E=[]
for f in act:
    z=rec*np.exp(-2j*np.pi*f*t/fs)
    c=np.convolve(z,np.ones(W),'valid')
    E.append(np.abs(c))
E=np.array(E)  # 12 x n
lo=E[:4].argmax(0);hi=E[4:].argmax(0)
lab=lo*8+hi
ch=np.nonzero(np.diff(lab))[0]
# cluster change points
pts=[];prev=-1000
for c in ch:
    if c-prev>20: pts.append(c)
    prev=c
pts=np.array(pts)+W//2
print(len(pts));print(pts[:20]);print(np.diff(pts)[:40])
d=np.diff(pts);print(d.tolist())
