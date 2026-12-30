from lib import *;import numpy as np,itertools,random
A=load(6);s=A[0][1]['samples.json'];R=s['rows'];B=s['bound'];print(len(R))
X=np.array([r['features'] for r in R],float);Y=np.array([r['output'] for r in R],float)
best=None
for i,j in itertools.combinations(range(6),2):
  M=np.c_[np.ones(len(R)),X,X[:,i]*X[:,j]]
  for _ in range(400):
    idx=random.sample(range(len(R)),8)
    try:c=np.linalg.solve(M[idx],Y[idx])
    except np.linalg.LinAlgError:continue
    cr=np.round(c)
    if abs(c-cr).max()>1e-6 or abs(cr).max()>B or cr[-1]==0:continue
    n=(abs(M@cr-Y)<.5).sum()
    if best is None or n>best[0]:best=(n,i,j,cr.astype(int))
n,i,j,c=best;print(best)
M=np.c_[np.ones(len(R)),X,X[:,i]*X[:,j]];bad=[R[k]['id'] for k in range(len(R)) if abs(M[k]@c-Y[k])>.5]
a1='%d,%d|%s|%s'%(i,j,','.join(map(str,c)),','.join(sorted(bad)));print(a1,len(bad))
t,fs=A[1];cd=fs['card.json'];im=ppm(fs['film.ppm']);print(im.shape)
pro={k['nibble']:k['samples'][1] for k in cd['calibration']};pv=np.array([pro[k] for k in range(16)])
red=im[:,:,0];nib=abs(red[:,:,None]-pv).argmin(2)
print('err',abs(red-pv[nib]).max())
rows=[np.roll(nib[r],cd['row_left_shifts'][r]) for r in range(im.shape[0])]
q=np.concatenate(rows);b=bytes(int(q[k])*16+int(q[k+1]) for k in range(0,len(q)-1,2))[:cd['size']]
print(hashlib.sha256(b).hexdigest()==cd['archive_sha256']);a2=b[256:304].decode();print(repr(a2))
save(6,[a1,a2])
