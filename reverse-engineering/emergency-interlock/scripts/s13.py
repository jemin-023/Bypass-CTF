import json,itertools,hashlib
from collections import defaultdict
g=json.load(open('note13.json'))['evidence'][0]['json'];p=g['p'];L=defaultdict(list)
for l,b,a in g['probes']:L[l].append((b,a))
R={};tot=0
for l,P in sorted(L.items()):
    n=len(P[0][0]);res=[]
    for i in range(n):
        for j in range(n):
            if i==j:continue
            for (b1,a1),(b2,a2) in itertools.combinations(P,2):
                d=(b1[j]-b2[j])%p
                if not d:continue
                y1,y2=a1[i]-b1[i],a2[i]-b2[i];a=(y1-y2)*pow(d,-1,p)%p;b=(y1-a*b1[j])%p
                if not a:continue
                s=0
                for x,y in P:
                    z=x[:];z[i]=(z[i]+a*x[j]+b)%p;s+=z==y
                res.append((s,i,j,a,b))
    res=sorted(set(res),reverse=True);print(l,len(P),res[:2]);R[l]=res[0][1:];tot+=len(P)-res[0][0]
print('faulty',tot,set(g['program'])-set(R))
c=g['terminal'][:]
for l in reversed(g['program']):
    i,j,a,b=R[l];c[i]=(c[i]-a*c[j]-b)%p
s=','.join(map(str,c));print(s,hashlib.sha256(s.encode()).hexdigest()==g['answer_sha256']);open('a13.txt','w').write(s)
