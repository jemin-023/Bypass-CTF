import sys,json,hashlib,itertools,numpy as np
from PIL import Image
from collections import defaultdict,Counter
im=Image.open(sys.argv[1]);a=np.array(im);p=np.array(im.getpalette()).reshape(-1,3);O=sys.argv[2]
g=defaultdict(list)
for i,c in enumerate(p):g[tuple(int(x) for x in c)].append(i)
G=list(g.values());col=np.zeros(256,int)
for k,ix in enumerate(G):
    for i in ix:col[i]=k
n=288;cells=a.reshape(n,8,n,8).transpose(0,2,1,3).reshape(n,n,64)
W=np.zeros((256,256));bad=0
sub=cells[78:286,40:248].reshape(-1,64)
for c in sub:
    u=np.unique(c)
    if len(set(col[u]))!=len(u):bad+=1;continue
    W[np.ix_(u,u)]+=1
print('cells w/ inconsistent alias',bad)
# greedy align colours to inks
lab=-np.ones(256,int);k0=max(range(64),key=lambda k:W[G[k]].sum())
for r,i in enumerate(G[k0]):lab[i]=r
todo=set(range(64))-{k0}
while todo:
    best=None
    for k in todo:
        M=np.array([[W[i][lab==r].sum() for r in range(4)] for i in G[k]])
        s=sorted(((sum(M[x,q[x]] for x in range(4)),q) for q in itertools.permutations(range(4))),reverse=True)
        v=(s[0][0]-s[1][0],k,s[0][1],s[0][0]/max(M.sum(),1))
        if best is None or v[0]>best[0]:best=v
    _,k,q,f=best
    if best[0]<5 or f<.99:print('weak',best)
    for x in range(4):lab[G[k][x]]=q[x]
    todo.remove(k)
L=lab[cells];Y=np.zeros((n,n),int);pur=np.zeros((n,n))
for y in range(n):
    for x in range(n):
        c=np.bincount(L[y,x],minlength=4);Y[y,x]=c.argmax();pur[y,x]=c.max()/64
print('purity',pur[78:286,40:248].min(),pur.min());Y=Y[78:286,40:248]
P=list(itertools.permutations(range(4)));X=lambda i,j:hashlib.sha256(json.dumps([i,j],separators=(',',':')).encode()).digest()[0]%4
A=[[X(i,j) for j in range(16)] for i in range(16)]
C=[None]*208;R=[None]*208;R[0]=(0,1,2,3)
# anchors: brute alternating, start guesses from R0 via search over R1..R3
def fit(pairs,compose):  # returns perms consistent with all
    return [q for q in P if all(compose(q,x)==y for x,y in pairs)]
def anchors():
    def rec(i,Cc):
        if i==16:return [R[:16],Cc]
        for q in P:
            N=[]
            inv=[q.index(v) for v in range(4)]
            for j in range(16):
                f=[c for c in Cc[j] if c[A[i][j]]==inv[Y[i,j]]]
                if not f:break
                N.append(f)
            else:
                R[i]=q;r=rec(i+1,N)
                if r:return r
    N=[[c for c in P if c[A[0][j]]==Y[0,j]] for j in range(16)]
    return rec(1,N)
r=anchors();assert r,'anchor fail'
R[:16]=r[0];print('col cands',[len(c) for c in r[1]]);C[:16]=[c[0] for c in r[1]]
idx={}
def rail(v,known):
    q=v[8:12];ck=v[12:16];s=sum(q)%4;x=q[0]^q[1]^q[2]^q[3]
    return ck==[s,x,3,2]
ri=[];ci=[]
for i in range(16,208):
    f=[q for q in P if all(q[C[j][j%4]]==Y[i,j] for j in range(8))];assert len(f)==1,(i,len(f));R[i]=f[0]
    v=[C[j].index(R[i].index(Y[i,j])) for j in range(16)];assert rail(v,0),v;ri.append(v[8]*64+v[9]*16+v[10]*4+v[11])
for j in range(16,208):
    f=[q for q in P if all(R[i][q[i%4]]==Y[i,j] for i in range(8))];assert len(f)==1,(j,len(f));C[j]=f[0]
    v=[C[j].index(R[i].index(Y[i,j])) for i in range(16)];assert rail(v,0),v;ci.append(v[8]*64+v[9]*16+v[10]*4+v[11])
print(sorted(ri)==list(range(192)),sorted(ci)==list(range(192)),max(ri))
D=np.zeros((192,192),int)
for i in range(192):
    for j in range(192):D[ri[i],ci[j]]=C[j+16].index(R[i+16].index(Y[i+16,j+16]))
q=D.ravel().reshape(-1,4);b=bytes((q@[64,16,4,1]).astype('uint8'));open(O+'/inner.bin','wb').write(b)
print(len(b),b.find(b'DRWR'),b[:300]);l=int.from_bytes(b[4:6],'big');print(l,b[6:6+l][:3000])
