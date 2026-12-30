import sys;sys.path.insert(0,'/root')
from lib import *
import random,zlib
c=load(35,0,'calibration.json');k=load(35,0,'capture.json');p=c['modulus'];print({a:(b if len(str(b))<200 else (len(b),b[:2])) for a,b in c.items()})
perm=[max(range(6),key=lambda j:sum(l['canonical'][j]==l['exported'][i] for l in c['channel_labels'])) for i in range(6)];print(perm)
key=[a for a in c if isinstance(c[a],list) and a!='channel_labels'][0];T=c[key];vs=[x for x in T[0] if x!='id'];print(vs)
X=lambda t:t[vs[0]];Y=lambda t:t[vs[1]]
rnd=random.Random(1);b=(0,)
for _ in range(3000):
    s=rnd.sample(T,7);M=[gsolve([X(t)+[1,Y(t)[i]] for t in s],p) for i in range(6)]
    if None in M: continue
    bad=[t['id'] for t in T if any((sum(u*v for u,v in zip(X(t)+[1],M[i]))-Y(t)[i])%p for i in range(6))]
    if len(T)-len(bad)>b[0]: b=(len(T)-len(bad),M,bad)
print(b[0],len(T),b[2]);M=b[1];pv=k['initial_feedback'];o=''
for e in k['blocks']:
    x=gsolve([M[i][:6]+[e[i]-M[i][6]] for i in range(6)],p);o+=''.join(k['alphabet'][(a-q)%p] for a,q in zip(x,pv))
    pv=[0]*6
    for i in range(6): pv[perm[i]]=e[i]
print(o)
ln=[v for a,v in k.items() if 'len' in a];cand=[o[:i] for i in range(len(o),len(o)-6,-1) if zlib.crc32(o[:i].encode())==k['crc32']];print(cand)
q=load(35,1);inv={z:y for _,y,z in q['probes']};r=','.join(str(inv[t]) for t in q['target']);print(chk(q,r))
trysave(35,[[z+'|'+','.join(sorted(b[2])) for z in cand],r])
