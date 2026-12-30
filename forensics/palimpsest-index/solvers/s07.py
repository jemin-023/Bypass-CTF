import sys;sys.path.insert(0,'/root')
from lib import *
import struct
o=load(7,0,'card.json');print({k:v for k,v in o.items() if k!='samples'});n=o['size']
pl=[]
for i in range(8):
    d=open(B+f'pages/07/rec0_planes_{i}.rle','rb').read();b=[]
    for k in range(0,len(d),5): b+=[d[k]]*struct.unpack('<I',d[k+1:k+5])[0]
    pl.append(b)
print([len(p) for p in pl])
m={}
for i in range(8): # exported bit i = src bit j ^ pol
    m[i]=max((sum(((e>>i)&1)==(((s>>j)&1)^p) for s,e in o['samples']),j,p) for j in range(8) for p in(0,1))
print(m)
for rev in(0,1):
    out=bytes(sum((pl[7-i if rev else i][t]^m[i][2])<<m[i][1] for i in range(8)) for t in range(n))
    if hashlib.sha256(out).hexdigest()==o['archive_sha256']: a=out[256:304].decode();print('ok',a)
o=load(7,1,'parse.json');print({k:v for k,v in o.items() if k not in('rules','leaf_costs','terminals')})
T=o['terminals'];N=len(T);res=[]
for lab in(lambda i:T[i],lambda i:i):
    D={}
    for i in range(N):
        for A in o['symbols']: D[i,i+1,A]=(o['leaf_costs'][A][T[i]],f'{A}({lab(i)})')
    for l in range(2,N+1):
        for i in range(N-l+1):
            for A,L,R,c in o['rules']:
                for k in range(i+1,i+l):
                    x=D.get((i,k,L));y=D.get((k,i+l,R))
                    if x and y:
                        v=(x[0]+y[0]+c,f'{A}({x[1]},{y[1]})')
                        if (i,i+l,A) not in D or v<D[i,i+l,A]: D[i,i+l,A]=v
    v=D[0,N,o['root']];res.append(f'{v[0]}|{v[1]}')
print(res);trysave(7,[a,res])
