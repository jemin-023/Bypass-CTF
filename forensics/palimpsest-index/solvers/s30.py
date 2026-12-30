import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter
import random
rnd=random.Random(1);o=load(30,0);p=o['p'];PR=o['probes'];print({k:v for k,v in o.items() if k!='probes'},len(PR));M=[]
for i in range(6):
    b=(0,)
    for _ in range(300):
        x=gsolve([a+[1,y[i]] for a,y in rnd.sample(PR,7)],p)
        if x: b=max(b,(sum((sum(u*v for u,v in zip(a+[1],x))-y[i])%p==0 for a,y in PR),x))
    print(b[0],end=' ');M.append(b[1])
tk=lambda o:[v for k,v in o.items() if isinstance(v,list) and k!='probes'][0]
t=tk(o);t=t if isinstance(t[0],list) else [t[i:i+6] for i in range(0,len(t),6)]
r=[]
for y in t: r+=gsolve([m[:6]+[c-m[6]] for m,c in zip(M,y)],p)
msg=bytes(r).rstrip(b'\0').decode();print(msg,chk(o,msg))
o=load(30,1);p=o['p'];n=17;PR=o['probes'];print({k:v for k,v in o.items() if k!='probes'},len(PR));A=[]
for sg in(1,-1):
    C=Counter()
    for a,y in PR:
        x=gsolve([[a[(i-sg*j)%n] for j in range(n)]+[y[i]] for i in range(n)],p)
        if x: C[tuple(x)]+=1
    k,c=C.most_common(1)[0];print(sg,c)
    t=tk(o);t=t if isinstance(t[0],list) else [t[i:i+n] for i in range(0,len(t),n)];r=[]
    # y_i=sum_j k_j a_{i-sg j}
    for y in t:
        rows=[]
        for i in range(n):
            w=[0]*n
            for j in range(n): w[(i-sg*j)%n]+=k[j]
            rows.append(w+[y[i]])
        r+=gsolve(rows,p) or [999]*n
    if max(r)<256:
        s=bytes(r).rstrip(b'\0').decode('latin1');print(s,chk(o,s))
        if chk(o,s): A.append(s)
trysave(30,[msg,A[:1]])
