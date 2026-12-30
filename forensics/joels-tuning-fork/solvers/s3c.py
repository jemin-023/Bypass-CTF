import numpy as np,json
rec=np.load('p3_recording.npy').astype(float);fs=8000
nom=np.array([375,450,600,825,1125,1350,1425,1500,1725,1875,1950,2250]);act=nom/0.975
t=np.arange(len(rec))
Z=np.array([np.concatenate([[0],np.cumsum(rec*np.exp(-2j*np.pi*f*t/fs))]) for f in act])
def score(bounds):
    sc=0;labs=[]
    for a,b in zip(bounds[:-1],bounds[1:]):
        a2=a+(b-a)//8;b2=b-(b-a)//8
        e=np.abs(Z[:,b2]-Z[:,a2])
        sc+=e[:4].max()+e[4:].max();labs.append((e[:4].argmax(),e[4:].argmax()))
    return sc,labs
best=[]
for first in (0,1):
  for S in np.arange(600,650,1.0):
    for D in np.arange(40,110,1.0):
      for s in range(165,185,2):
        durs=[S if (k%2==0)!=(first==1) else S+D for k in range(77)]
        b=np.round(s+np.concatenate([[0],np.cumsum(durs)])).astype(int)
        if b[-1]>len(rec): continue
        sc,_=score(b);best.append((sc,first,S,D,s))
best.sort(reverse=True);print(best[:8])
