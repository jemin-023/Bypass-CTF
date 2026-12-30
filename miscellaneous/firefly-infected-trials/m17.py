from lib2 import *
d=obs(17,0)[0];pr=d['probes'];N=len(pr);n=32;A=(1<<N)-1
X=[sum((x>>i&1)<<k for k,(x,y) in enumerate(pr)) for i in range(n)];Y=[sum((y>>i&1)<<k for k,(x,y) in enumerate(pr)) for i in range(n)]
E=[];
for i in range(1,n):
    t=Y[i]^Y[0];E.append(min((min((e:=(t^X[a]^X[b]).bit_count()),N-e),a,b,int(e>N/2)) for a in range(n) for b in range(a)))
print(max(e[0] for e in E));z=set.intersection(*[{e[1],e[2]} for e in E]);assert len(z)==1;z=z.pop()
pm=[z]+[e[1]+e[2]-z for e in E];c=[0]+[e[3] for e in E];assert sorted(pm)==list(range(n))
rows=[]
for x,y in pr:
    s=sum((y>>i&1)^(x>>pm[i]&1)^c[i] for i in range(n));assert min(s,n-s)<=2;rows.append(x|1<<n|int(s>16)<<n+1)
m,Nul=gf2(rows,n+1);assert not Nul
out=[]
for y in d['target']:
    C=[]
    for l in(0,1):
        x=sum(((y>>i&1)^c[i]^l)<<pm[i] for i in range(n))
        if ((x|1<<n)&m).bit_count()&1==l:C.append(x.to_bytes(4,'little'))
    out.append(C)
print(out);C1=[b''.join(q).rstrip(b'\0').decode('latin1') for q in itertools.product(*out)]
C1=[s for s in C1 if hashlib.sha256(s.encode('latin1')).hexdigest()==d['answer_sha256']];print(C1)
d=obs(17,1)[0];w=d['weights'];h=17
def half(o):
    T=[(0,0,0)]*(1<<h)
    for m in range(1,1<<h):
        b=m.bit_length()-1;a=T[m^1<<b];T[m]=(a[0]+w[o+b],a[1]+(o+b+1)**3,a[2]+1)
    return T
L=defaultdict(list)
for m,t in enumerate(half(0)):L[t].append(m)
C2=[]
for m,t in enumerate(half(h)):
    for q in L.get((d['sum']-t[0],d['check']-t[1],15-t[2]),()):
        s=','.join(str(i) for i in range(34) if (q|m<<h)>>i&1);print(s,hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']);C2.append(s)
multi(17,C1,C2)
