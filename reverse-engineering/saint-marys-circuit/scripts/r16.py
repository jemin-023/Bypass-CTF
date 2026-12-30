from lib import *
O=sys.argv[1]
d=load(O,16,1)[0]['json']
mons=[0]+[1<<i for i in range(8)]+[1<<i|1<<j for i in range(8) for j in range(i)]
row=lambda x:sum(1<<k for k,m in enumerate(mons) if x&m==m)
F=[]
for b in range(8):
    R=[(row(x),y>>b&1) for x,y in d['examples']]
    while 1:
        s=solve(random.sample(R,44),37)
        if s is None:continue
        e=sum(par(s&a)!=y for a,y in R)
        if e<30:break
    print(e,end=' ');F.append(s)
P=[sum(par(F[b]&row(x))<<b for b in range(8)) for x in range(256)];print(sorted(P)==list(range(256)))
m=bytes(P.index(c) for c in d['ciphertext']);print(m,zlib.crc32(m)==d['crc32'])
a1=m.decode()+'|'+bytes(P).hex()
d=load(O,16,3)[0]['json'];p=d['p'];by=defaultdict(list)
for l,x,y in d['probes']:by[l].append((x,y))
L={}
for l,v in by.items():
    b=(0,)
    for (x,X),(y,Y) in itertools.combinations(v,2):
        if x==y:continue
        a=(X-Y)*pow(x-y,-1,p)%p;c=(X-a*x)%p;b=max(b,(sum((a*u+c-w)%p==0 for u,w in v),a,c))
    print(l,len(v),b);L[l]=b[1:]
for pr in(d['program'][::-1],d['program']):
    s=d['terminal']
    for l in pr:s=(s-L[l][1])*pow(L[l][0],-1,p)%p
    if chk(str(s),d):break
save(O,16,a1,str(s))
