import sys;sys.path.insert(0,'/root')
from lib import *
o=load(15,0);print({k:v for k,v in o.items() if k!='records'})
q=[v for k,v in o.items() if isinstance(v,list) and k!='records'][0]
A=[]
for sg in(1,-1):
    g={};ok=1
    for st,r,c in o['records']:
        c=c[-r*sg%16:]+c[:-r*sg%16]
        for i,v in enumerate(c): ok&=g.setdefault((st+i)%101,v)==v
    print(ok,len(g))
    if ok: a=','.join(str(g[i%101]) for i in q);print(a,chk(o,a) if 'answer_sha256' in o else '');A.append(a)
o=load(15,1);x=0;M=1
for p,s,t,a,b,qd,cu in o['rows']:
    v=[v for v in range(p) if (v*v-s*v+t)%p==0 and (a*v*v+b*v-qd)%p==0 and (v**3+3*v+5-cu)%p==0];assert len(v)==1,v
    x+=M*((v[0]-x)*pow(M,-1,p)%p);M*=p
print(x,x<2**105,chk(o,str(x)));trysave(15,[A,str(x)])
