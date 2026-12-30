exec(open('lib.py').read())
import numpy as np
J=load(8);D=J[0][0]['json'];C=D['costs'];n=len(C)
pre=[0]*n
for a,b in D['precedence']:pre[b]|=1<<a
import functools
@functools.lru_cache(None)
def f(node,vis):
    if vis==(1<<n)-1: return (0,(node,)) if node==14 else (10**9,())
    best=(10**9,())
    for v in range(n):
        if not vis>>v&1 and C[node][v] is not None and pre[v]&vis==pre[v] and not(v==14 and vis|1<<v!=(1<<n)-1):
            c,p=f(v,vis|1<<v);cand=(c+C[node][v],(node,)+p)
            if cand<best:best=cand
    return best
c,p=f(0,1);assert len(p)==n;a1=f"{c}|{','.join(map(str,p))}"
K=J[1][0]['json'];P=J[1][1]['json']
ids=[s[0] for s in K['stars']];Z=np.array([complex(s[1],s[2]) for s in K['stars']]);ix={s:i for i,s in enumerate(ids)}
F=np.array([complex(*q) for q in P['fiducials']]);det=np.array([complex(*q) for q in P['detected_stars']])
cand=[ix[s] for s in P['possible_fiducial_ids']];lo,hi=P['scale_bounds'];tol=P['matching_tolerance']
allp=np.concatenate([det,F])
found={}
for refl in (False,True):
    W=np.conj(Z) if refl else Z
    Wc=W[cand];m=len(cand)
    for i,j in itertools.combinations(range(5),2):
        A=(F[j]-F[i])/(Wc[None,:]-Wc[:,None]+np.eye(m))
        T=F[i]-A*Wc[:,None]
        ok=(np.abs(A)>0.3)&(np.abs(A)<3.5)&~np.eye(m,dtype=bool)
        for a,b in zip(*np.nonzero(ok)):
            q=A[a,b]*Wc+T[a,b]
            d=np.abs(q[None,:]-F[:,None]).min(1)
            if (d<8).sum()<5:continue
            proj=A[a,b]*W+T[a,b];al,tl=A[a,b],T[a,b]
            for it in range(4):
                proj=al*W+tl
                dist=np.abs(proj[:,None]-det[None,:]);nn=dist.argmin(0);good=dist[nn,np.arange(len(det))]<(8 if it<3 else tol)
                if good.sum()<10:break
                X=np.c_[W[nn[good]],np.ones(good.sum())]
                al,tl=np.linalg.lstsq(X,det[good],rcond=None)[0]
            else:
                proj=al*W+tl;dist=np.abs(proj[:,None]-det[None,:]);nn=dist.argmin(0);good=dist[nn,np.arange(len(det))]<=tol
                stars=frozenset(ids[k] for k in nn[good])
                fd=np.abs(proj[cand][None,:]-F[:,None]);fid=tuple(sorted(ids[cand[k]] for k in fd.argmin(1)))
                if len(stars)>=30:
                    found[(refl,stars,fid)]=(int(good.sum()),len(stars),abs(al),fd.min(1).max())
for k,v in found.items():print(k[0],v,k[2])
good=[k for k,v in found.items() if v[1]==42 and lo<=v[2]<=hi]
assert len(good)==1,len(good)
a2=','.join(sorted(good[0][1]))+'|'+','.join(good[0][2])
finish(8,[a1,a2])
