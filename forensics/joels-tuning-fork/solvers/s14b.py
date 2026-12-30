import json,numpy as np
d=json.load(open('pages/page14.txt'));o=d['evidence'][0]['json'];N=o['nominal_samples']
P=np.array(o['pilot'],float)
def tmpl(s,L,mode):
    n=np.arange(L)
    if mode==0: ph=2*np.pi*(14*n/N+s*n*n/(2*N*N))
    elif mode==1: ph=2*np.pi*(14*n/N+s*n*n/(2*N*L))
    return np.exp(1j*ph)
def fit(seg,s,L,mode):
    t=tmpl(s,L,mode);return abs(np.vdot(t,seg))/np.sqrt(L)/np.linalg.norm(seg)
for mode in (0,1):
    best=max(((fit(P[:L],s,L,mode),s,L) for s in range(-16,17) for L in range(79,98)));print(mode,best)
