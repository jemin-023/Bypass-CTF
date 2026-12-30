import numpy as np
WIRINGS=[(sw,si,sq) for sw in (0,1) for si in (1,-1) for sq in (1,-1)]
def fix(raw,w):
    sw,si,sq=w
    a=raw[:,1] if sw else raw[:,0]; b=raw[:,0] if sw else raw[:,1]
    return np.stack([si*a,sq*b],1)
def parse_passes(x,meta):
    acq=meta['acquisition']; L=acq['fixed_pass_frames']
    sync=np.array(acq['sync_iq'])
    P=x.reshape(-1,L,2)
    out={}
    for raw in P:
        found=None
        for lag in range(acq['receiver_lag_frames'][0],acq['receiver_lag_frames'][1]+1):
            for w in WIRINGS:
                seg=fix(raw[lag:lag+len(sync)],w)
                if np.array_equal(seg,sync): found=(lag,w);break
            if found: break
        assert found
        lag,w=found
        c=fix(raw[lag:],w)
        ad=c[11:13]
        b=(ad[0,0]-1000)//73; r=(-700-ad[0,1])//41
        assert tuple(ad[0])==(1000+73*b,-700-41*r) and tuple(ad[1])==(-1200-13*r,400+31*b),ad
        cal=c[13:13+120].reshape(8,3,5,2)
        obs=c[133:133+8192]
        out[(b,r)]=(cal,obs)
    return out
def channel_matrix(ps,bank,R=10):
    M=np.zeros((3,R,8),complex)
    for r in range(R):
        cal,_=ps[(bank,r)]
        for s in range(8):
            reps=cal[s]  # (3,5,2)
            v=np.zeros((5,2),int)
            for f in range(5):
                for k in range(2):
                    vals=list(reps[:,f,k])
                    v[f,k]=max(set(vals),key=vals.count)
            assert np.all(v[3:]==0)
            c=(v[:,0]+1j*v[:,1])/2500
            assert np.allclose(c,np.round(c.real)+1j*np.round(c.imag))
            M[:,r,s]=c[:3]
    return M
def recover_sources(ps,bank,R=10):
    M=channel_matrix(ps,bank,R)
    Y=np.stack([ps[(bank,r)][1] for r in range(R)])  # R,N,2
    erased=(Y[:,:,0]==32767)&(Y[:,:,1]==32767)
    Yc=Y[:,:,0]+1j*Y[:,:,1]
    N=Y.shape[1]
    S=np.zeros((8,N),complex)
    maxres=0
    for n in range(N):
        live=~erased[:,n]
        rhs=Yc[live,n].copy()
        for t in (1,2):
            if n-t>=0: rhs-=M[t][live]@S[:,n-t]
        A=M[0][live]
        sol=np.linalg.lstsq(A,rhs,rcond=None)[0]
        sol=np.round(sol.real)+1j*np.round(sol.imag)
        res=np.abs(A@sol-rhs).max()
        maxres=max(maxres,res)
        S[:,n]=sol
    return S,maxres,erased.sum(0).max()
