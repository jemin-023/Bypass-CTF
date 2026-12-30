from lib import *
import numpy as np
from itertools import combinations
J=note(2)['evidence'][0]['json']; n=24
def pats(cl):
    runs=cl['runs']; miss=[i for i,r in enumerate(runs) if r is None]; rem=cl['total']-sum(r or 0 for r in runs)
    out=[]
    opts=[()] if not miss else [(a,rem-a) for a in range(1,rem)] if len(miss)==2 else None
    k=len(runs); free=n-cl['total']-(k-1)
    for o in opts:
        r=list(runs)
        for i,v in zip(miss,o): r[i]=v
        for c in combinations(range(free+k),k):
            m=0
            for i,(p,l) in enumerate(zip(c,r)):
                s=p-i+sum(r[:i])+i; m|=((1<<l)-1)<<s
            out.append(m)
    a=np.unique(np.array(out,dtype=np.int64)); return ((a[:,None]>>np.arange(n))&1).astype(np.int8)
L=[pats(c) for c in J['rows']+J['columns']]; print([len(x) for x in L])
def prop(L,G):
    ch=True
    while ch:
        ch=False
        for i in range(2*n):
            line=G[i] if i<n else G[:,i-n]
            kn=line>=0
            P=L[i]; P=P[(P[:,kn]==line[kn]).all(1)]; L[i]=P
            if len(P)==0: return False
            s=P.sum(0); new=np.where(s==0,0,np.where(s==len(P),1,-1))
            if ((new>=0)&(line<0)).any(): line[(new>=0)]=new[new>=0]; ch=True
    for reg,t in checks:
        v=G[reg]; 
        if (v==1).sum()>t or (v>=0).sum()-(v==1).sum()>len(v)-t: return False
    return True
I=np.arange(n);M=lambda a,b:tuple(np.array([(r,c) for r in range(a,a+12) for c in range(b,b+12)]).T)
checks=[(M(a,b),t) for (a,b),t in zip([(0,0),(0,12),(12,0),(12,12)],J['quadrants'])]+[((I,I),J['diagonals'][0]),((I,n-1-I),J['diagonals'][1])]
sol=[];nodes=0
def rec(L,G):
    global nodes; nodes+=1
    if not prop(L,G): return
    if (G>=0).all(): sol.append(G.copy()); print('sol',len(sol),nodes); return
    i=min((i for i in range(2*n) if len(L[i])>1),key=lambda i:len(L[i])); 
    line=G[i] if i<n else G[:,i-n]; u=np.where(line<0)[0]; f=L[i][:,u].mean(0); j=u[abs(f-.5).argmin()]
    for v in(1,0):
        H=G.copy()
        if i<n: H[i,j]=v
        else: H[j,i-n]=v
        rec(list(L),H)
        if len(sol)>5: return
rec(L,-np.ones((n,n),np.int8)); print(len(sol),nodes)
for g in sol: ans(2,''.join(map(str,g.ravel())))
