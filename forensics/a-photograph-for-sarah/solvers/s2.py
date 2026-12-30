import sys,json,numpy as np,itertools
D=sys.argv[1]
cat=json.load(open(D+'/catalog.json'))['stars']; pl=json.load(open(D+'/plate.json'))
ids=[s[0] for s in cat]; C=np.array([s[1:] for s in cat],float); idx={s:i for i,s in enumerate(ids)}
det=np.array(pl['detected_stars'],float); fid=np.array(pl['fiducials'],float)
cand=[idx[i] for i in pl['possible_fiducial_ids']]
lo,hi=pl['scale_bounds']; tol=pl['matching_tolerance']
def cz(a): return a[...,0]+1j*a[...,1]
Cz=cz(C); Dz=cz(det); Fz=cz(fid)
res=[]
for i,j in itertools.permutations(cand,2):
    for refl in (0,1):
        ci=Cz[i].conj() if refl else Cz[i]; cj=Cz[j].conj() if refl else Cz[j]
        a=(Fz[1]-Fz[0])/(cj-ci); b=Fz[0]-a*ci
        if not lo<=abs(a)<=hi: continue
        T=lambda z: a*(z.conj() if refl else z)+b
        P=T(Cz[cand])
        m=[i,j]; ok=True
        for k in range(2,5):
            d=np.abs(P-Fz[k]); q=d.argmin()
            if d[q]>tol*2 or cand[q] in m: ok=False;break
            m.append(cand[q])
        if not ok: continue
        # refine least squares
        src=np.array([Cz[t].conj() if refl else Cz[t] for t in m]); dst=Fz
        A=np.vstack([src,np.ones(5)]).T; sol=np.linalg.lstsq(A,dst,rcond=None)[0]
        a,b=sol
        allP=a*(Cz.conj() if refl else Cz)+b
        dd=np.abs(allP[:,None]-Dz[None,:])
        matched=[s for s in range(len(ids)) if dd[s].min()<=tol and s not in m]
        fe=np.abs(a*src+b-dst).max()
        res.append((len(matched),fe,abs(a),refl,sorted(ids[t] for t in m),sorted(ids[s] for s in matched)))
res.sort(key=lambda r:(-r[0]))
for r in res[:5]: print(r[0],round(r[1],2),round(r[2],3),r[3],r[4])
r=res[0]; print(','.join(r[5])+'|'+','.join(r[4]))
open('/root/w/a2.txt','w').write(','.join(r[5])+'|'+','.join(r[4]))
