import sys;sys.path.insert(0,'/root')
from lib import *
import glob
import numpy as np
o=load(8,0,'card.json');d=open(B+'pages/08/rec0_capture.bin','rb').read()
r=max((sum((m*x+b)%256==y for x,y in o['calibration']),m,b) for m in range(1,256,2) for b in range(256));print(r)
_,m,b=r;iv=pow(m,-1,256);p=o['initial_feedback'];out=b''
for c in d: out+=bytes([((c-b)*iv%256)^p]);p=c
assert hashlib.sha256(out).hexdigest()==o['archive_sha256'];a=out[256:304].decode();print(a)
card=load(8,1,'mural-card.json');n=card['size'];th=card['threshold']
E={}
for f in glob.glob(B+'pages/08/rec1_tiles_*.ppm'):
    x=open(f,'rb').read();im=np.frombuffer(x[-24*24*3:],np.uint8).reshape(24,24,3).astype(int)
    E[f.split('tiles_')[1][:-4]]=[im[0,1:23],im[1:23,23],im[23,22:0:-1],im[22:0:-1,0]]
ids=sorted(E);dark={(t,e):E[t][e].max()<=6 for t in ids for e in range(4)}
print(len(ids),sum(dark.values()))
# side s (0 top 1 right 2 bottom 3 left) after k cw turns = edge (s-k)%4
M={}
F=np.array([E[t][e].ravel() for t in ids for e in range(4)]);G=np.array([E[t][e][::-1].ravel() for t in ids for e in range(4)])
DD=np.abs(F[:,None]-G[None]).sum(2)<=th
from collections import Counter
print(Counter(DD.sum(1)))
ix={(t,e):i*4+e for i,t in enumerate(ids) for e in range(4)}
sols=[]
g=[None]*49
sys.setrecursionlimit(10000)
def go(p,used):
    if p==49: sols.append(','.join(f'{t}:{k}' for t,k in g));return
    r,c=divmod(p,n)
    for t in ([card['anchor']] if p==0 else ids):
        if t in used: continue
        for k in range(4):
            e=[(s-k)%4 for s in range(4)]
            if dark[t,e[0]]!=(r==0) or dark[t,e[1]]!=(c==n-1) or dark[t,e[2]]!=(r==n-1) or dark[t,e[3]]!=(c==0): continue
            if c and not DD[ix[g[p-1][0],(1-g[p-1][1])%4],ix[t,e[3]]]: continue
            if r and not DD[ix[g[p-n][0],(2-g[p-n][1])%4],ix[t,e[0]]]: continue
            g[p]=(t,k);go(p+1,used|{t})
            if len(sols)>3: return
go(0,frozenset());print(sols);trysave(8,[a,sols])
