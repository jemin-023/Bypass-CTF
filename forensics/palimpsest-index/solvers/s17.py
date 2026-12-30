import sys;sys.path.insert(0,'/root')
from lib import *
o=load(17,0);print({k:(v if k!='probes' else len(v)) for k,v in o.items()})
m=[]
for i in range(32):
    c=sorted(((sum(((y>>i)&1)==((x>>j)&1)^p for x,y in o['probes']),j,p) for j in range(32) for p in(0,1)),reverse=True);m.append(c[0][1:]);assert c[0][0]-c[1][0]>2,c[:2]
assert len({a for a,_ in m})==32
tk=[k for k,v in o.items() if isinstance(v,list) and k!='probes'][0]
b=b''.join(sum((((y>>i)&1)^p)<<j for i,(j,p) in enumerate(m)).to_bytes(4,'little') for y in o[tk]);print(b);a=b.rstrip(b'\0').decode();print(chk(o,a) if 'answer_sha256' in o else '')
o=load(17,1,'inventory.json');it=o['items'];rest={k:v for k,v in o.items() if k!='items'};print(len(it),rest)
au=rest.get('audit',rest);print(au)
cc=[v for v in au.values() if isinstance(v,list)][0]
cl=lambda c:sum(1<<(5*c) for _ in(0,))
def half(I):
    r=[(0,0,0,0)]
    for i in I: x=it[i];r+=[(k|1<<i,a+x['mass'],b+x['flux'],c+(1<<5*x['class'])) for k,a,b,c in r]
    return r
n=len(it);h=n//2;d={t[1:]:t[0] for t in half(range(h))}
Tm=[v for k,v in au.items() if 'mass' in k][0];Tf=[v for k,v in au.items() if 'flux' in k][0];Tc=sum(v<<5*i for i,v in enumerate(cc))
A=[]
for k,x,y,c in half(range(h,n)):
    q=d.get((Tm-x,Tf-y,Tc-c))
    if q is not None: A.append(','.join(sorted(it[i]['id'] for i in range(n) if (q|k)>>i&1)))
print(A);trysave(17,[a,A])
