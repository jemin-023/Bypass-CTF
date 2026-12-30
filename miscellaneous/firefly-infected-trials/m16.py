from lib2 import *
d=obs(16,0)[0];P=d['p'];F={}
for L in 'ABCDEFG':
    V=[(x,y) for l,x,y in d['probes'] if l==L];b=(0,)
    for (x,y),(u,v) in itertools.combinations(V,2):
        a=(y-v)*pow(x-u,-1,P)%P;c=(y-a*x)%P;b=max(b,(sum((a*s+c-t)%P==0 for s,t in V),a,c))
    print(L,len(V),b);F[L]=b[1:]
x=d['terminal']
for L in reversed(d['program']):a,c=F[L];x=(x-c)*pow(a,-1,P)%P
print(x,hashlib.sha256(str(x).encode()).hexdigest()==d['answer_sha256'])
d=obs(16,1)[0];v=list(map(int,d['terminal']))
for i,j,c in reversed(d['operations']):v[i]-=c*v[j]**2
s=','.join(map(str,v));print(s,hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256'])
multi(16,[str(x)],[s])
