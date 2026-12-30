from lib import *
O=sys.argv[1]
d=load(O,11,1)[0]['json'];p=d['prime'];n=d['numerator_degree'];m=d['denominator_degree'];R=d['rows']
ev=lambda c,x:sum(a*pow(x,i,p) for i,a in enumerate(c))%p
while 1:
    q=random.sample(R,n+m+1)
    s=solvep([[pow(x,i,p) for i in range(n+1)]+[-y*pow(x,i,p)%p for i in range(m)] for x,y in q],[[y*pow(x,m,p)%p] for x,y in q],p)
    if not s:continue
    s=[v[0] for v in s];P=s[:n+1];Q=s[n+1:]+[1]
    bad=[x for x,y in R if ev(P,x)!=y*ev(Q,x)%p]
    if len(bad)<=d['faults']:break
print(len(bad));J=lambda v:','.join(map(str,v))
a1=J(P)+'|'+J(Q)+'|'+J(sorted(bad))
d=load(O,11,3)[0]['json'];p=d['modulus'];k=d['order'];T=d['traces']
while 1:
    q=random.sample(T,k);s=solvep([t[:k][::-1] for t in q],[[t[k]] for t in q],p)
    if not s:continue
    c=[v[0] for v in s]
    if sum(sum(a*b for a,b in zip(c,t[:k][::-1]))%p==t[k] for t in T)>k+10:break
def run(s,n):
    h=list(s)
    for _ in range(n):h.append(sum(a*b for a,b in zip(c,h[::-1]))%p)
    return h[k:]
print(Counter(sum(a!=b for a,b in zip(run(t[:k],7),t[k:])) for t in T))
a2=J(c)+'|'+J(run(d['terminal_seed'],d['forecast_count']))
print(a1);print(a2);save(O,11,a1,a2)
