from lib import *
from itertools import permutations,product
from collections import Counter
J=note(12)['evidence'][0]['json'];o=[]
for s in sorted(J['scans'],key=lambda s:s['id']):
    r=[]
    for p in permutations(range(3)):
        for g in product((1,-1),repeat=3):
            C=Counter(tuple(G[i]-g[i]*q[p[i]] for i in range(3)) for G in J['global'] for q in s['points'])
            t,n=C.most_common(1)[0];r.append((n,p,g,t))
    r.sort(reverse=True);print(s['id'],r[:2]);n,p,g,t=r[0]
    o.append(s['id']+':'+','.join(map(str,p+g+t)))
ans(12,';'.join(o))
