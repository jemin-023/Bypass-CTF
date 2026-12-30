import sys;sys.path.insert(0,'/root')
from lib import *
from itertools import permutations
o=load(13,0);p=o['p'];print({k:v for k,v in o.items() if k!='shares'},len(o['shares']))
X={((x*x+17*x+9)%p,(x**3+3*x)%p):x for x in range(1,101)}
pts=[(X[a,b],y) for a,b,y in o['shares']]
c=bw(pts,12,9,p);print(c,sum(sum(v*pow(x,i,p) for i,v in enumerate(c))%p!=y for x,y in pts));r=','.join(map(str,c));print(chk(o,r) if 'answer_sha256' in o else '')
o=load(13,1);b=o['bases'];print({k:v for k,v in o.items() if k!='probes'})
T=[]
for v,d in o['probes']:
    q=[]
    for x in b: q.append(v%x);v//=x
    T.append((q,d))
# exported pos i <- digit pos j
C=[[j for j in range(len(b)) if all(q[j]==d[i] for q,d in T)] for i in range(len(b))];print(C)
t=o['target'];q=[None]*len(b)
for i,c in enumerate(C): q[c[0]]=t[i]
v=0
for x,d in zip(b[::-1],q[::-1]): v=v*x+d
print(v,chk(o,str(v)) if 'answer_sha256' in o else '');trysave(13,[r,str(v)])
