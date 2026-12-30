from lib import *;import itertools,math;import numpy as np;from collections import Counter
A=load(28);cat=A[0][1]['catalog.json']['stars'];pl=A[0][1]['plate.json']
S={s[0]:complex(s[1],s[2]) for s in cat};F=[complex(*f) for f in pl['fiducials']];cand=pl['possible_fiducial_ids']
D=np.array([complex(*d) for d in pl['detected_stars']]);tol=pl['matching_tolerance']
CA=np.array(list(S.values()));CI=list(S.keys())
best=None
for refl in(0,1):
  cv=lambda z:z.conjugate() if refl else z
  for a,b in itertools.permutations(cand,2):
    za,zb=cv(S[a]),cv(S[b]);m=(F[1]-F[0])/(zb-za)
    if not(pl['scale_bounds'][0]<=abs(m)<=pl['scale_bounds'][1]):continue
    t=F[0]-m*za;used={a,b};ok=True
    for f in F[2:]:
      mt=[c for c in cand if c not in used and abs(m*cv(S[c])+t-f)<=15]
      if len(mt)!=1:ok=False;break
      used.add(mt[0])
    if not ok:continue
    ids=sorted(used,key=lambda c:min(range(5),key=lambda k:abs(m*cv(S[c])+t-F[k])))
    Z=np.array([cv(S[c]) for c in ids]);Fm=np.array([F[min(range(5),key=lambda k:abs(m*cv(S[c])+t-F[k]))] for c in ids])
    X=np.c_[Z,np.ones(5)];sol=np.linalg.lstsq(X,Fm,rcond=None)[0];m,t=sol[0],sol[1]
    if max(abs(m*Z+t-Fm))>tol:continue
    img=m*(CA.conjugate() if refl else CA)+t
    dist=np.abs(img[:,None]-D[None,:]);mn=dist.min(1)
    genuine=[CI[i] for i in np.where(mn<=tol)[0] if CI[i] not in used]
    print(refl,a,b,abs(m),sorted(used),len(genuine))
    if len(genuine)==pl['genuine_stars']:best=(sorted(genuine),sorted(used))
a1=','.join(best[0])+'|'+','.join(best[1]);print(a1)
cl=A[1][1]['clouds.json'];G={tuple(g) for g in cl['global']};Ga=cl['global'];out=[]
for sc in sorted(cl['scans'],key=lambda s:s['id']):
  bestt=(0,)
  for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1,-1),repeat=3):
      c=Counter()
      for l in sc['points']:
        r=[sg[i]*l[perm[i]] for i in range(3)]
        for g in Ga:c[(g[0]-r[0],g[1]-r[1],g[2]-r[2])]+=1
      t,n=c.most_common(1)[0]
      if n>bestt[0]:bestt=(n,perm,sg,t)
  n,perm,sg,t=bestt;print(sc['id'],n)
  out.append('%s:%s'%(sc['id'],','.join(map(str,list(perm)+list(sg)+list(t)))))
a2=';'.join(out);print(a2);save(28,[a1,a2])
