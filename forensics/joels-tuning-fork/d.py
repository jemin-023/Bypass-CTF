import sys,json,wave,math
import numpy as np
w=wave.open(sys.argv[1]);y=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
cfg=json.load(open(sys.argv[2]))
print(len(cfg['notebook']['pages']), [list(p.keys()) for p in cfg['notebook']['pages']][:3])
h=y[:5]/100;print('h',h,y[:32])
T={
'two-tone':lambda k,t:(np.sin(2*np.pi*(3+k//4)*t)+np.cos(2*np.pi*(8+k%4)*t))/2,
'phase':lambda k,t:np.cos(2*np.pi*5*t+np.pi*k/8),
'chirp':lambda k,t:np.sin(2*np.pi*(2*t+(k+2)*t*t/2)),
'position':lambda k,t:np.where(np.floor(16*t)==k,1,-0.15),
'amplitude':lambda k,t:(k-7.5)/8*np.sin(2*np.pi*4*t),
'parallel':lambda k,t:sum(((1 if (k>>j)&1 else -1)*np.sin(2*np.pi*(j+2)*t)) for j in range(4))/4,
}
allbytes=b''
for bu in cfg['bursts']:
    s=bu['frame_start'];n=bu['frame_count'];S=bu['symbol_samples']
    yy=y[s:s+n];x=np.zeros(n)
    for t in range(n):
        acc=yy[t]-sum(h[d]*x[t-d] for d in range(1,5) if t-d>=0)
        x[t]=acc/h[0]
    tt=np.arange(S)/S
    labs=[];errs=[]
    for i in range(n//S):
        seg=x[i*S:(i+1)*S]
        e=[np.sum((seg-1200*T[bu['mode']](k,tt))**2) for k in range(16)]
        k=int(np.argmin(e));labs.append(k);errs.append(sorted(e)[1]/max(e[k],1e-9))
    # solve affine from prefix
    pre=bu['known_prefix'];sol=None
    for a in range(1,16,2):
        for bb in range(16):
            if all((a*p+bb)%16==labs[i] for i,p in enumerate(pre)): sol=(a,bb)
    a,bb=sol;ai=pow(a,-1,16)
    orig=[(ai*(k-bb))%16 for k in labs]
    nib=orig[3:]
    by=bytes(nib[i]*16+nib[i+1] for i in range(0,len(nib)-1,2))
    print(bu['mode'],sol,len(labs),min(errs),orig[:3],by)
    allbytes+=by
print(allbytes.hex())
open('/tmp/ctf/data/token.txt','w').write(allbytes.hex())
