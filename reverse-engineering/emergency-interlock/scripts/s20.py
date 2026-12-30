import json,itertools,hashlib
from collections import defaultdict
g=json.load(open('note20.json'))['evidence'][0]['json'];p=g['p'];L=defaultdict(list)
for l,x,y in g['probes']:L[l].append((x,y))
R={}
for l,P in sorted(L.items()):
    r=[]
    for (x,y),(u,v) in itertools.combinations(P,2):
        if x==u:continue
        a=(y-v)*pow(x-u,-1,p)%p;b=(y-a*x)%p;r.append((sum((a*s+b-t)%p==0 for s,t in P),a,b))
    r=sorted(set(r),reverse=True);print(l,len(P),r[:2]);R[l]=r[0][1:]
c=g['terminal']
for l in reversed(g['program']):a,b=R[l];c=(c-b)*pow(a,-1,p)%p
print(c,hashlib.sha256(str(c).encode()).hexdigest()==g['answer_sha256']);open('a20.txt','w').write(str(c))
