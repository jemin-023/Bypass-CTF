from lib import *
O=sys.argv[1]
d=load(O,9,1)[0]['json']
def bus(P,n):
    R=[]
    for s in range(n):
        R.append(max((Counter(x[i]^y[s] for x,y in P).most_common(1)[0][1],i,Counter(x[i]^y[s] for x,y in P).most_common(1)[0][0]) for i in range(n)))
    print(R,len(P));assert sorted(r[1] for r in R)==list(range(n));return [r[1:] for r in R]
B=bus(d['probes'],7);o=[]
for t in d['target']:
    v=[None]*7
    for s,(i,m) in enumerate(B):
        if t[s] is not None:v[i]=t[s]^m
    if None in v:
        k=v.index(None);x=0
        for q in v:x^=q or 0
        v[k]=x
    o+=v[:6]
a1=bytes(o).decode('latin1');chk(a1,d)
d=load(O,9,3)[0]['json'];B=bus(d['assembly'],4)
def dec(ph):
    v=[0]*4
    for s,(i,m) in enumerate(B):v[i]=ph[s]^m
    return v
rol=lambda a,b:((a<<b)|(a>>(8-b)))&255
def step(r,k,a,b,c,inv=0):
    if k==0:r[a]^=r[b]^r[c]
    elif k==1:r[a]=(r[a]+(r[c]-r[b] if inv else r[b]-r[c]))&255
    elif k==2:r[a]=rol(r[a],(-r[b] if inv else r[b])&7)
    else:r[a],r[b]=r[b],r[a]
ops=sorted({dec(i)[0] for t in d['traces'] for i in t[1]}|{dec(i)[0] for i in d['program']});print(ops)
S=[]
for p in itertools.permutations(range(4)):
    m=dict(zip(ops,p))
    for b,I,af in d['traces']:
        r=list(b)
        for i in I:
            o,a,x,y=dec(i);step(r,m[o],a,x,y)
        if r!=af:break
    else:S.append(m)
print(S);m=S[0];r=list(d['terminal'])
for i in reversed(d['program']):
    o,a,x,y=dec(i);step(r,m[o],a,x,y,1)
a2=bytes(r).hex();chk(a2,d);save(O,9,a1,a2)
