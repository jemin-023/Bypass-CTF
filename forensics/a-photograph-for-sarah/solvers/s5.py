import sys,json,random,numpy as np
d=json.load(open(sys.argv[1]))['binary-calibration.json' if False else 0] if False else json.load(open(sys.argv[1]))
W=d['width']; tr=d['traces']
bits=lambda v:[(v>>i)&1 for i in range(W)]
X=np.array([bits(a)+[1] for a,b in tr],np.uint8); Y=np.array([bits(b) for a,b in tr],np.uint8)
def solve(A,b):
    A=A.copy()%2; b=b.copy()%2; n=A.shape[1]; r=0; piv=[]
    for c in range(n):
        p=next((i for i in range(r,len(A)) if A[i,c]),None)
        if p is None: return None
        A[[r,p]]=A[[p,r]]; b[[r,p]]=b[[p,r]]
        for i in range(len(A)):
            if i!=r and A[i,c]: A[i]^=A[r]; b[i]^=b[r]
        piv.append(c); r+=1
    return b[:n]
rng=random.Random(0); M=[]
for j in range(W):
    best=(-1,None)
    for _ in range(400):
        S=rng.sample(range(len(X)),25)
        s=solve(X[S],Y[S,j])
        if s is None: continue
        agree=int(((X@s)%2==Y[:,j]).sum())
        if agree>best[0]: best=(agree,s)
    print(j,best[0],end='; '); M.append(best[1])
M=np.array(M)  # W x (W+1)
A=M[:,:W]; c=M[:,W]
out=[]
for y in d['capture']:
    yb=(np.array(bits(y))^c)
    x=solve(A,yb)
    out.append('%05x'%sum(int(v)<<i for i,v in enumerate(x)))
print(); ans=','.join(out); print(ans); open('/root/w/a5.txt','w').write(ans)
