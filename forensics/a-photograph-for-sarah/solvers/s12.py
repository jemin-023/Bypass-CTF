import sys,json,itertools,numpy as np
from collections import Counter
d=json.load(open(sys.argv[1])); G=np.array(d['global'])
out=[]
for sc in sorted(d['scans'],key=lambda s:s['id']):
    L=np.array(sc['points']); best=[]
    for p in itertools.permutations(range(3)):
        for sg in itertools.product([1,-1],repeat=3):
            T=L[:,p]*np.array(sg)
            diff=(G[:,None,:]-T[None,:,:]).reshape(-1,3)
            c=Counter(map(tuple,diff)).most_common(1)[0]
            best.append((c[1],p,sg,c[0]))
    best.sort(reverse=True); print(sc['id'],best[0][0],best[1][0])
    _,p,sg,t=best[0]
    out.append(sc['id']+':'+','.join(map(str,list(p)+[1 if s>0 else -1 for s in sg]+list(map(int,t)))))
ans=';'.join(out); print(ans); open('/root/w/a12.txt','w').write(ans)
