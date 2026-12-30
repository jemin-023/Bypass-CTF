import sys,json,random,numpy as np
from collections import Counter
d=json.load(open(sys.argv[1])); W=d['width'];H=d['height']; n=W*H; ms=d['measurements']
T=[];t=[]
for r in range(H):
    row=np.zeros(n); row[r*W:(r+1)*W]=1; T.append(row); t.append(d['row_totals'][r])
for c in range(W):
    row=np.zeros(n); row[c:n:W]=1; T.append(row); t.append(d['column_totals'][c])
M=np.array([mm['mask'] for mm in ms],float); y=np.array([mm['reading'] for mm in ms],float)
rng=random.Random(0); sols=Counter()
for it in range(200000):
    S=rng.sample(range(len(ms)),28)
    A=np.vstack(T+[M[S]]); b=np.array(t+list(y[S]))
    x,res,rk,_=np.linalg.lstsq(A,b,rcond=None)
    if rk<n: continue
    if not np.allclose(A@x,b,atol=1e-6): continue
    xr=np.round(x)
    if np.abs(x-xr).max()>1e-6 or xr.min()<0 or xr.max()>d['max_cell']: continue
    good=int((np.abs(M@xr-y)<1e-6).sum())
    key=tuple(xr.astype(int)); sols[key]=good
    if good==len(ms)-d['faults']: break
print(it, sorted(sols.values(),reverse=True)[:5])
x=np.array(max(sols,key=sols.get)); bad=sorted(ms[k]['id'] for k in range(len(ms)) if abs(M[k]@x-y[k])>1e-6)
ans=''.join(map(str,x))+'|'+','.join(bad); print(ans); open('/root/w/a8.txt','w').write(ans)
