from lib import *
from sympy import primerange
from sympy.ntheory import sqrt_mod
import base64
O=sys.argv[1]
D=load(O,20,1);K=D[0]['json'];C=D[1]['json']
r=sorted(((sum((a*b+c-z)%p==0 for a,b,c,z in K['register_tests']),p) for p in primerange(*K['prime_interval'])),reverse=True);print(r[:2]);p=r[0][1]
b=(0,)
for (x,X),(y,Y) in itertools.combinations(K['tag_calibration'],2):
    a=(X-Y)*pow(x-y,-1,p)%p;c=(X-a*x)%p;b=max(b,(sum((a*u+c-w)%p==0 for u,w in K['tag_calibration']),a,c))
print(b);_,ga,bi=b;n=C['degree']
R=[((t['tag']-bi)*pow(ga,-1,p)%p,*t['pair']) for t in C['rows']]
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
def interp(pts,k):
    s=solvep([[pow(x,i,p) for i in range(k)] for x,_ in pts],[[y] for _,y in pts],p);return s and [v[0] for v in s]
while 1:
    s=interp([(x,(a+b)%p) for x,a,b in random.sample(R,n+1)],n+1)
    good=s and [r for r in R if ev(s,r[0])==(r[1]+r[2])%p]
    if good and len(good)>=len(R)-C['corrupted_pairs']:break
q=interp([(x,a*b%p) for x,a,b in good],2*n+1);assert q
E=[-4*c%p for c in q]
for i in range(n+1):
    for j in range(n+1):E[i+j]=(E[i+j]+s[i]*s[j])%p
r=[0]*(n+1);r[n]=sqrt_mod(E[2*n],p)
for k in range(n-1,-1,-1):r[k]=(E[n+k]-sum(r[i]*r[n+k-i] for i in range(k+1,n)))*pow(2*r[n],-1,p)%p
i2=pow(2,-1,p);f,g=sorted(([(a+b)*i2%p for a,b in zip(s,r)],[(a-b)*i2%p for a,b in zip(s,r)]))
bad=sorted(x for x,a,b in R if sorted((ev(f,x),ev(g,x)))!=sorted((a,b)));print(len(bad))
J=lambda v:','.join(map(str,v));a1=f'{p},{ga},{bi}|'+J(f)+'|'+J(g)+'|'+J(bad)
D=load(O,20,3);fx=[(t['logical'],bytes.fromhex(t['packed'])) for t in D[0]['json']['fixtures']]
B=[]
for s in range(3):
    m=max((Counter(l[i]^k[s] for l,k in fx).most_common(1)[0][::-1]+(i,) for i in range(3)),key=lambda z:z[0]);B.append((m[2],m[1]))
print(B,m)
def dec(st):
    o=[]
    for i in range(0,len(st),3):
        v=[0]*3
        for s,(f_,m) in enumerate(B):v[f_]=st[i+s]^m
        o.append(v)
    return o
rol=lambda a,b:((a<<(b%8))|(a>>(8-b%8)))&255
NM=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def step(r,op,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+b)&255
    elif op=='ROL': r[a]=rol(r[a],b)
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+r[b])&255
    elif op=='MUL': r[a]=r[a]*(b|1)&255
    else: r[a]^=r[b]
W=D[1]['json'];n=W['registers'];T=[(bytes.fromhex(t['before']),dec(bytes.fromhex(t['packed_stream'])),bytes.fromhex(t['exported_after'])) for t in W['traces']]
ops=sorted({i[0] for t in T for i in t[1]});print(ops);sols=[]
for pm in itertools.permutations(NM):
    m=dict(zip(ops,pm));cand=[set(range(n)) for _ in range(n)]
    try:
        for x,I,e in T:
            r=list(x)
            for o,a,b in I:step(r,m[o],a,b)
            if sorted(r)!=sorted(e):break
            cand=[{c for c in cand[s] if r[c]==e[s]} for s in range(n)]
        else:
            if all(cand):sols.append((m,cand))
    except IndexError:pass
print(sols);m,cand=sols[0];bus=[min(c) for c in cand];assert len(set(bus))==n
r=[0]*n
for s,v in enumerate(bytes.fromhex(D[3]['json']['exported'])):r[bus[s]]=v
prog=base64.b64decode(D[2]['base64']);print(len(prog)%3)
for o,a,b in reversed(dec(prog)):
    k=m[o]
    if k=='ADD': r[a]=(r[a]-b)&255
    elif k=='ROL': r[a]=rol(r[a],-b%8)
    elif k=='MIX': r[a]=(r[a]-r[b])&255
    elif k=='MUL': r[a]=r[a]*pow(b|1,-1,256)&255
    else: step(r,k,a,b)
a2='|'.join([bytes(r).hex(),J([b[0] for b in B]),J([b[1] for b in B]),J(bus),','.join(f'{o}:{m[o]}' for o in ops)])
print(a1);print(a2);save(O,20,a1,a2)
