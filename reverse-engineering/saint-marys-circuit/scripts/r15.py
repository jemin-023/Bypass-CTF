from lib import *
from sympy.ntheory import sqrt_mod
O=sys.argv[1]
d=load(O,15,1)[0]['json'];w,h=d['width'],d['height'];p=10007
base=[([int(i//w==r) for i in range(36)],d['row_totals'][r]) for r in range(h)]+[([int(i%w==c) for i in range(36)],d['column_totals'][c]) for c in range(w)]
M=d['measurements'];A=[(m['mask'],m['reading']) for m in M]
while 1:
    q=base+random.sample(A,26);s=solvep([a for a,_ in q],[[b%p] for _,b in q],p)
    if not s:continue
    s=[v[0] for v in s]
    if max(s)>3:continue
    bad=[m['id'] for m,(a,b) in zip(M,A) if sum(x*y for x,y in zip(a,s))!=b]
    if len(bad)<=d['faults']:break
a1=''.join(map(str,s))+'|'+','.join(sorted(bad));print(a1)
d=load(O,15,3)[0]['json'];p=d['modulus'];n=d['degree_each']
R=[(r['x'],*r['unordered_pair']) for r in d['rows'] if r.get('unordered_pair') and None not in r['unordered_pair']];print(len(R))
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
def interp(pts,k):
    s=solvep([[pow(x,i,p) for i in range(k)] for x,_ in pts],[[y] for _,y in pts],p);return s and [v[0] for v in s]
while 1:
    s=interp([(x,(a+b)%p) for x,a,b in random.sample(R,n+1)],n+1)
    good=[r for r in R if ev(s,r[0])==(r[1]+r[2])%p]
    if len(good)>=len(R)-d['bad_pairs']:break
print(len(good));q=interp([(x,a*b%p) for x,a,b in good],2*n+1);assert q
D=[-4*c%p for c in q]
for i in range(n+1):
    for j in range(n+1):D[i+j]=(D[i+j]+s[i]*s[j])%p
r=[0]*(n+1);r[n]=sqrt_mod(D[2*n],p)
for k in range(n-1,-1,-1):
    t=D[n+k]-sum(r[i]*r[n+k-i] for i in range(k+1,n));r[k]=t*pow(2*r[n],-1,p)%p
i2=pow(2,-1,p);f=[(a+b)*i2%p for a,b in zip(s,r)];g=[(a-b)*i2%p for a,b in zip(s,r)]
print(sum({ev(f,x),ev(g,x)}=={a,b} for x,a,b in R))
bad=sorted(x for x,a,b in R if sorted((ev(f,x),ev(g,x)))!=sorted((a,b)))
J=lambda v:','.join(map(str,v));f,g=sorted((f,g));a2=J(f)+'|'+J(g)+'|'+J(bad);print(a2);save(O,15,a1,a2)
