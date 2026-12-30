import sys;sys.path.insert(0,'/root')
from lib import *
import numpy as np, zlib
o=load(18,1,'codebook-calibration.json');c=load(18,1,'capture.json')
print({k:v for k,v in o.items() if k!='training'},{k:v for k,v in c.items() if k!='bits'})
def enc(n):
    d=[n>>3&1,n>>2&1,n>>1&1,n&1];w=[0]*8;w[3],w[5],w[6],w[7]=d
    w[1]=w[3]^w[5]^w[7];w[2]=w[3]^w[6]^w[7];w[4]=w[5]^w[6]^w[7];return w[1:]
P=[]
for i in range(7):
    s=sorted(((sum(enc(n)[j]^p==b[i] for n,b in o['training']),j,p) for j in range(7) for p in(0,1)),reverse=True);print(s[:2]);P.append(s[0][1:])
N=len(c['bits'])//7;tag=[[t['tag'] for t in sorted(o['plane_tags'],key=lambda t:t['actual_plane'])]]
order=[c['planes'].index(t) for t in tag[0]] if tag else list(range(7));print(order)
r2=None
import itertools
for order in [order]+list(itertools.permutations(range(7))):
    nb=[]
    for t in range(N):
        w=[0]*8
        for i in range(7): j,p=P[i];w[j+1]=int(c['bits'][order[i]*N+t])^p
        s=0
        for k in range(1,8):
            if w[k]: s^=k
        if s: w[s]^=1
        nb.append(w[3]<<3|w[5]<<2|w[6]<<1|w[7])
    b=bytes(nb[k]<<4|nb[k+1] for k in range(0,N-1,2))
    if zlib.crc32(b[:-4])==int.from_bytes(b[-4:],'big'):
        r2=b[:-4].decode()+'|'+','.join(str(j) for j,_ in P)+'|'+''.join(str(p) for _,p in P);print(order,r2);break
o=load(18,0,'damaged-clues.json');n=24;print({k:v for k,v in o.items() if k not in('rows','columns','cols')});CK='columns' if 'columns' in o else 'cols'
def pats(ln):
    R=ln['runs'];T=ln['total'];k=len(R);nul=[i for i,r in enumerate(R) if r is None];mis=T-sum(r or 0 for r in R);out=[]
    opts=[()] if not nul else [(mis,)] if len(nul)==1 else [(a,mis-a) for a in range(1,mis)]
    for op in opts:
        r=R[:]
        for i,v in zip(nul,op): r[i]=v
        free=n-sum(r)-(k-1)
        def go(i,pos,fr,m):
            if i==k: out.append(m);return
            for g in range(fr+1): go(i+1,pos+g+r[i]+1,fr-g,m|((1<<r[i])-1)<<(pos+g))
        if free>=0: go(0,0,free,0)
    return np.unique(np.array(out,np.int64))
A0=[pats(l) for l in o['rows']]+[pats(l) for l in o[CK]];print([len(a) for a in A0])
F=(1<<n)-1;sols=[]
q=[v for k,v in o.items() if 'quad' in k][0];dg=[v for k,v in o.items() if 'diag' in k];print(q,dg)
def final(A):
    g=[[int(a[0])>>c&1 for c in range(n)] for a in A[:n]];h=n//2
    Q=[sum(g[r][c] for r in range(a,a+h) for c in range(b,b+h)) for a in(0,h) for b in(0,h)]
    D=[sum(g[i][i] for i in range(n)),sum(g[i][n-1-i] for i in range(n))]
    return g,Q,D
def prop(A):
    A=A[:];K=[(0,0)]*48;ch=True
    while ch:
        ch=False
        for i,a in enumerate(A):
            on=int(np.bitwise_and.reduce(a));off=F&~int(np.bitwise_or.reduce(a));K[i]=(on,off)
        for i in range(48):
            js=range(24,48) if i<24 else range(24);b=i%24
            on=sum(1<<t for t,j in enumerate(js) if K[j][0]>>b&1);off=sum(1<<t for t,j in enumerate(js) if K[j][1]>>b&1)
            a=A[i];m=((a&on)==on)&((a&off)==0)
            if not m.all():
                a=a[m]
                if not len(a): return None
                A[i]=a;ch=True
    return A
cnt=0
def cells(A):
    on=np.array([[int(np.bitwise_and.reduce(a))>>c&1 for c in range(n)] for a in A[:n]]);up=np.array([[int(np.bitwise_or.reduce(a))>>c&1 for c in range(n)] for a in A[:n]]);return on,up
tgt=q if isinstance(q,list) else list(q.values());DT=[]
for d in dg: DT+=d if isinstance(d,list) else list(d.values()) if isinstance(d,dict) else [d]
def bound(A):
    lo,up=cells(A);h=12
    for M,f in((lo,lambda a,b:a<=b),(up,lambda a,b:a>=b)):
        Q=[M[a:a+h,b:b+h].sum() for a in(0,h) for b in(0,h)]+[np.trace(M),np.trace(M[:,::-1])]
        if not all(f(x,y) for x,y in zip(Q,tgt+DT)): return False
    return True
def solve(A):
    global cnt;cnt+=1
    A=prop(A)
    if A is None or not bound(A): return
    if all(len(a)==1 for a in A):
        g,Q,D=final(A);sols.append(''.join(str(v) for r in g for v in r));print('sol',Q,D);return
    i=min((k for k in range(48) if len(A[k])>1),key=lambda k:len(A[k]))
    a=A[i];d=int(np.bitwise_or.reduce(a))&~int(np.bitwise_and.reduce(a))
    b=min((abs(int(((a>>t)&1).sum())*2-len(a)),t) for t in range(n) if d>>t&1)[1]
    for v in(1,0):
        B2=A[:];B2[i]=a[((a>>b)&1)==v];solve(B2)
        if len(sols)>3: return
solve(A0);print(cnt,sols);trysave(18,[sols,r2])
