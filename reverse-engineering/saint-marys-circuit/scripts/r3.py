import sys,json,itertools,hashlib,random
O=sys.argv[1]
d=json.load(open(O+'/r3_1_DATA'))[0]['json']
M=65535
rol=lambda a,b:((a<<(b%16))|(a>>(16-b%16)))&M
def step(r,k,a,b):
    if k==0:r[a]^=b
    elif k==1:r[a]=(r[a]+b)&M
    elif k==2:r[a]=rol(r[a],b)
    elif k==3:r[a],r[b]=r[b],r[a]
    elif k==4:r[a]=(r[a]+r[b])&M
    elif k==5:r[a]=r[a]*(2*b+1)&M
    else:r[a]^=r[b]&0xfff0
ops=sorted({i[0] for t in d['probes'] for i in t[1]});print(ops)
sol=[]
for p in itertools.permutations(range(7),len(ops)):
    m=dict(zip(ops,p))
    try:
      for b,ins,af in d['probes']:
        r=list(b)
        for o,x,y in ins: step(r,m[o],x,y)
        if r!=af: break
      else: sol.append(m)
    except IndexError: pass
print(sol);m=sol[0]
r=list(d['terminal'])
for o,a,b in reversed(d['program']):
    k=m[o]
    if k==1:r[a]=(r[a]-b)&M
    elif k==2:r[a]=rol(r[a],-b%16)
    elif k==4:r[a]=(r[a]-r[b])&M
    elif k==5:r[a]=r[a]*pow(2*b+1,-1,65536)&M
    else:step(r,k,a,b)
a1=','.join(map(str,r));print(a1,hashlib.sha256(a1.encode()).hexdigest()==d['answer_sha256'])
d=json.load(open(O+'/r3_3_DATA'))[0]['json'];w=d['width'];T=d['traces']
def solve(rows,n): # rows (mask,rhs) -> unique sol or None
    piv={}
    for a,y in rows:
        for c,(pa,py) in piv.items():
            if a>>c&1:a^=pa;y^=py
        if a==0:
            if y:return None
            continue
        c=a.bit_length()-1
        for k,(pa,py) in list(piv.items()):
            if pa>>c&1:piv[k]=(pa^a,py^y)
        piv[c]=(a,y)
    return sum(piv[c][1]<<c for c in piv) if len(piv)==n else None
random.seed(1);masks=[]
par=lambda x:x.bit_count()&1
for b in range(w):
    R=[(x|1<<w,y>>b&1) for x,y in T]
    while 1:
        s=solve(random.sample(R,w+3),w+1)
        if s is None:continue
        e=sum(par(s&a)!=y for a,y in R)
        if e<=d['max_faults_per_output_bit']:break
    masks.append(s);print(e,end=' ')
out=[]
for c in d['capture']:
    out.append(solve([(masks[b]&((1<<w)-1),(c>>b&1)^(masks[b]>>w)) for b in range(w)],w))
a2=','.join(f'{v:05x}' for v in out);print(a2)
open(O+'/a3','w').write(a1+'\n'+a2)
