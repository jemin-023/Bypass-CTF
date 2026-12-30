import sys, numpy as np
from PIL import Image
g=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
N=19
T=[g[:,39*(p//2)+20*(p%2):39*(p//2)+20*(p%2)+N] for p in range(16)]
T=[(t-t.mean())/t.std() for t in T]
pairs=[(2*p,2*p+1) for p in range(8)]+[(2*p+1,2*p) for p in range(8)]+[(2*p+1,2*p+2) for p in range(7)]+[(2*p+2,2*p+1) for p in range(7)]
FB={j:np.conj(np.fft.fft2(T[j])) for j in range(16)}
yy,xx=np.mgrid[0:N,0:N]
mats=[(a,b,c,d) for a in range(N) for b in range(N) for c in range(N) for d in range(N) if (a*d-b*c)%N]
best={pr:(0,None) for pr in pairs}
Ts=np.stack(T)
for k in range(0,len(mats),2000):
    ms=np.array(mats[k:k+2000])
    # index maps: new[y,x] = old[(a*y+b*x)%N,(c*y+d*x)%N]
    Y=(ms[:,0,None,None]*yy+ms[:,1,None,None]*xx)%N
    X=(ms[:,2,None,None]*yy+ms[:,3,None,None]*xx)%N
    for (i,j) in pairs:
        A=Ts[i][Y,X]           # (m,N,N)
        C=np.real(np.fft.ifft2(np.fft.fft2(A)*FB[j]))/(N*N)
        m=np.abs(C).reshape(len(ms),-1).max(1)
        q=int(m.argmax())
        if m[q]>best[(i,j)][0]: best[(i,j)]=(float(m[q]),tuple(ms[q]))
for pr,v in best.items(): print(pr,round(v[0],3),v[1])
