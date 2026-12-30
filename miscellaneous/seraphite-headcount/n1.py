from lib import *
import numpy as np
J={}
for e in note(1)['evidence']: J.update(e['json'])
S={s:complex(x,y) for s,x,y in J['stars']}
key=[k for k in J if k not in('stars','fiducials','possible_fiducial_ids','genuine_stars','scale_bounds','matching_tolerance')]
print(key,[str(J[k])[:80] for k in key])
det=np.array([complex(*p) for k in key for p in J[k]]) 
F=np.array([complex(*p) for p in J['fiducials']]); C=J['possible_fiducial_ids']; ids=list(S); Z=np.array([S[i] for i in ids]); cz=np.array([S[i] for i in C])
res=[]
for refl in(0,1):
    z=cz.conj() if refl else cz; Zr=Z.conj() if refl else Z
    for i in range(60):
        for j in range(60):
            if i==j: continue
            a=(F[1]-F[0])/(z[j]-z[i]) if z[i]!=z[j] else 0
            if not .79<abs(a)<2.41: continue
            b=F[0]-a*z[i]; d=abs(F[:,None]-(a*z+b)[None]); m=d.argmin(1)
            if d.min(1).max()>12 or len(set(m))<5: continue
            # refine
            fz=z[m]; X=fz;Y=F
            for it in range(8):
                A=np.c_[X,np.ones(len(X))]; a,b=np.linalg.lstsq(A,Y,rcond=None)[0]
                D=abs(det[:,None]-(a*Zr+b)[None]); k=D.argmin(1); ok=D.min(1)<=4
                X=np.r_[fz,Zr[k[ok]]];Y=np.r_[F,det[ok]]
            res.append((ok.sum(),len(set(k[ok])),abs(a),refl,abs(F-a*fz-b).max(),D.min(1)[ok].max() if ok.any() else 0,sorted(ids[q] for q in set(k[ok])),sorted(C[q] for q in m)))
res.sort(key=lambda r:-r[1])
for r in res[:4]: print(r)
r=res[0]; print(len(r[6])); ans(1,','.join(r[6])+'|'+','.join(r[7]))
