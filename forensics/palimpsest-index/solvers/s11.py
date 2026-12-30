import sys;sys.path.insert(0,'/root')
from lib import *
import numpy as np
from collections import Counter
o=load(11,0,'binary-calibration.json');n=o['width'];print({k:(v if not isinstance(v,list) else len(v)) for k,v in o.items()})
A=[];cst=[]
for j in range(n):
    a=np.zeros(1<<n,np.int32)
    for x,y in o['traces']: a[x]+=1-2*((y>>j)&1)
    h=1
    while h<1<<n:
        a=a.reshape(-1,2,h);a=np.stack([a[:,0]+a[:,1],a[:,0]-a[:,1]],1).reshape(-1);h*=2
    i=int(np.abs(a).argmax());A.append(i);cst.append(int(a[i]<0));s=np.sort(np.abs(a))[-2:];print(j,s,end=' ')
key=[k for k in o if k not in('width','traces') and isinstance(o[k],list)][0]
def inv(y):
    rows=[(A[j],((y>>j)&1)^cst[j]) for j in range(n)];x=0
    for c in range(n):
        p=next(k for k in range(c,n) if rows[k][0]>>c&1);rows[c],rows[p]=rows[p],rows[c]
        rows=[(r^rows[c][0],b^rows[c][1]) if k!=c and r>>c&1 else (r,b) for k,(r,b) in enumerate(rows)]
    return sum(b<<c for c,(r,b) in enumerate(rows))
r=','.join('%05x'%inv(y) for y in o[key]);print('\n',r)
o=load(11,1,'placement.json');P=o['placement'];D=o['distance'];print([k for k in o]);W=o[[k for k in o if k not in('sites','distance','placement')][0]]
N=11;I=10**9
mn=[min(c for c in row if c is not None) for row in P];suf=[sum(mn[i:]) for i in range(N+1)]
best=[I,[]]
def go(i,used,a,c):
    if c+suf[i]>best[0]: return
    if i==N:
        if c<best[0]: best[:]=[c,[a]]
        else: best[1].append(a)
        return
    op=sorted((P[i][s]+sum(W[i][k]*D[s][a[k]] for k in range(i)),s) for s in range(N) if not used>>s&1 and P[i][s] is not None)
    for d,s in op: go(i+1,used|1<<s,a+[s],c+d)
go(0,0,[],0);print(best)
trysave(11,[r,[','.join(map(str,a))+f'|{best[0]}' for a in best[1]]])
