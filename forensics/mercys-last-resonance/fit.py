import numpy as np
FS=24000; N=8192
def inst_freq(s):
    a=s[:-1]; b=s[1:]
    ok=(np.abs(a)>0)&(np.abs(b)>0)
    ang=np.angle(b*np.conj(a)); ang=np.where(ang<0,ang+2*np.pi,ang)
    f=ang*FS/(2*np.pi)
    w=np.minimum(np.abs(a),np.abs(b))**2
    n=np.arange(N-1)
    return n[ok],f[ok],w[ok]
def ufun(n,clock):
    x=n/N; return x+clock*x*(1-x)/16
def fit(n,f,w,clock,rho,deg):
    u=ufun(n,clock)
    A=np.stack([u**k for k in range(deg+1)],1)
    y=f*(1+rho*u/4)
    sw=np.sqrt(w)
    c,*_=np.linalg.lstsq(A*sw[:,None],y*sw,rcond=None)
    r=y-A@c
    return c,np.sqrt(np.sum(w*r*r)/np.sum(w))
