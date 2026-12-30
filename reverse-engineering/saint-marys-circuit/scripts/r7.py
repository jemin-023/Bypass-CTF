from lib import *
O=sys.argv[1]
d=load(O,7,1)[0]['json'];q=251;R=[]
for a in range(1,q):
  for per in range(5,11):
    C=[Counter() for _ in range(per)];z=Counter();tot=0
    for m,c in d['probes']:
        z[(c[0]-m[0])%q]+=1
        for i in range(1,len(m)): C[i%per][(c[i]-m[i]-a*c[i-1])%q]+=1;tot+=1
    R.append((tot-sum(x.most_common(1)[0][1] for x in C),per,a,[x.most_common(1)[0][0] for x in C],z.most_common(2)))
R.sort(key=lambda t:t[0]);print(R[:3])
_,per,a,k,z=R[0];t=d['target']
m=[(t[0]-z[0][0])%q]+[(t[i]-k[i%per]-a*t[i-1])%q for i in range(1,len(t))]
a1=bytes(m).decode('latin1');chk(a1,d)
d=load(O,7,3)[0]['json'];p=d['p'];n=5;by=defaultdict(list)
for l,b,e in d['probes']:by[l].append((b,e))
L={}
for l,v in sorted(by.items()):
    best=(-1,)
    for i in range(n):
      for j in range(n):
        if i==j:continue
        for (x,X),(y,Y) in itertools.combinations(v,2):
            if (x[j]-y[j])%p==0:continue
            a=((X[i]-x[i])-(Y[i]-y[i]))*pow(x[j]-y[j],-1,p)%p;b=(X[i]-x[i]-a*x[j])%p
            if not a:continue
            s=0
            for u,U in v:
                w=list(u);w[i]=(w[i]+a*w[j]+b)%p;s+=w==U
            if s>best[0]:best=(s,i,j,a,b)
    print(l,len(v),best);L[l]=best[1:]
r=list(d['terminal'])
for l in reversed(d['program']):
    i,j,a,b=L[l];r[i]=(r[i]-a*r[j]-b)%p
a2=','.join(map(str,r))
if not chk(a2,d):
    r=list(d['terminal'])
    for l in d['program']:
        i,j,a,b=L[l];r[i]=(r[i]-a*r[j]-b)%p
    a2=','.join(map(str,r));chk(a2,d)
save(O,7,a1,a2)
