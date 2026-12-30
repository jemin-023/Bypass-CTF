import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter
from itertools import permutations,product
o=load(36,0,'phase-mesh.json');p=o['modulus'];N=o['nodes'];d={}
for r in o['readings']: d[r['a'],r['b']]=r['delta'];d[r['b'],r['a']]=-r['delta']%p
r0,v0=o['anchor'];ph={n:v0 for n in N if n==r0}
for n in N:
    if n!=r0: ph[n]=(v0+Counter((d[r0,c]+d[c,n])%p for c in N if c not in(r0,n)).most_common(1)[0][0])%p
while 1:
    nw={n:(v0 if n==r0 else Counter((ph[c]+d[c,n])%p for c in N if c!=n).most_common(1)[0][0]) for n in N}
    if nw==ph: break
    ph=nw
bad=sorted(r['id'] for r in o['readings'] if (ph[r['b']]-ph[r['a']]-r['delta'])%p);print(len(bad),len(o['readings']),{k:v for k,v in o.items() if k not in('nodes','readings')})
sup=[sum((ph[c]+d[c,n]-ph[n])%p==0 for c in N if c!=n) for n in N];print(min(sup),sup)
r=','.join(str(ph[n]) for n in N)+'|'+','.join(bad)
o=load(36,1,'clouds.json');G=[tuple(g) for g in o['global']];S=o[[k for k in o if k!='global'][0]];out=[]
it=S.items() if isinstance(S,dict) else [(s['id'],next(v for v in s.values() if isinstance(v,list))) for s in S]
for i,P in sorted(it):
    b=(0,)
    for q in permutations(range(3)):
        for s in product((1,-1),repeat=3):
            c=Counter(tuple(g[a]-s[a]*l[q[a]] for a in range(3)) for g in G for l in P);t,n=c.most_common(1)[0];b=max(b,(n,q,s,t))
    print(i,b,len(P));out.append(i+':'+','.join(map(str,b[1]+b[2]+b[3])))
trysave(36,[r,';'.join(out)])
