import numpy as np, sys, zlib, json, struct
P=257
def load(path):
    d=open(path,'rb').read()
    p=12; chunks={}
    while p<len(d):
        cid=d[p:p+4]; sz=struct.unpack('<I',d[p+4:p+8])[0]
        chunks[cid]=(p+8,sz); p+=8+sz+(sz&1)
    o,s=chunks[b'MRCY']; meta=json.loads(d[o:o+s])['register']
    o,s=chunks[b'data']
    x=np.frombuffer(d[o:o+s],dtype='<i2').reshape(-1,2).astype(float)
    return meta, x[:,0]+1j*x[:,1]
def templates(N=96,fs=24000):
    T=[]
    n=np.arange(N)
    for s in range(257):
        a,b=divmod(s,17)
        f=700+320*a+250*b*n/N
        phi=np.concatenate([[0],np.cumsum(2*np.pi*f/fs)[:-1]])
        T.append(np.exp(1j*phi))
    return np.array(T)
def demod(z,T):
    # z: (nsym,96). returns symbols, conj-orientation symbols, scores
    c1=np.abs(z@T.conj().T); c2=np.abs(z.conj()@T.conj().T)
    return c1,c2
def solve_mod(A,b,p=P):
    A=[list(r)+[bb] for r,bb in zip(A,b)]; n=len(A[0])-1; m=len(A)
    piv=[];r=0
    for c in range(n):
        k=next((i for i in range(r,m) if A[i][c]%p),None)
        if k is None: continue
        A[r],A[k]=A[k],A[r]; inv=pow(A[r][c],p-2,p)
        A[r]=[v*inv%p for v in A[r]]
        for i in range(m):
            if i!=r and A[i][c]%p:
                f=A[i][c]; A[i]=[(v-f*w)%p for v,w in zip(A[i],A[r])]
        piv.append(c); r+=1
    if any(A[i][n]%p for i in range(r,m)): return None
    x=[0]*n
    for i,c in enumerate(piv): x[c]=A[i][n]
    return x
def polyeval(c,x,p=P):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
def polydiv(num,den,p=P):
    num=list(num); out=[0]*(len(num)-len(den)+1); inv=pow(den[-1],p-2,p)
    for i in range(len(num)-len(den),-1,-1):
        q=num[i+len(den)-1]*inv%p; out[i]=q
        for j,d in enumerate(den): num[i+j]=(num[i+j]-q*d)%p
    return out, num[:len(den)-1]
def rs_decode(y,k=24,p=P):
    xs=list(range(1,len(y)+1))
    # fast path: interpolate from first k and check
    for e in range(0,(len(y)-k)//2+1):
        # unknowns: Q (k+e coeffs), E (e coeffs, monic)
        A=[];b=[]
        for x,yy in zip(xs,y):
            row=[pow(x,j,p) for j in range(k+e)]+[(-yy*pow(x,j,p))%p for j in range(e)]
            A.append(row); b.append(yy*pow(x,e,p)%p)
        sol=solve_mod(A,b)
        if sol is None: continue
        Q=sol[:k+e]; E=sol[k+e:]+[1]
        f,rem=polydiv(Q,E)
        if any(rem): continue
        errs=sum(polyeval(f,x)!=yy for x,yy in zip(xs,y))
        if errs<=(len(y)-k)//2: return f[:k],errs
    return None,None
