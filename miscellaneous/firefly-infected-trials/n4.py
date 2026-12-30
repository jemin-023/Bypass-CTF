from lib import *
d=D(4);ops=d['operations'];P=d['probes'];n=len(P);M=(1<<n)-1
I=[sum(p[0][i]<<k for k,p in enumerate(P)) for i in range(12)];T=[sum(p[1][i]<<k for k,p in enumerate(P)) for i in range(12)]
def ap(o,w):
    k,a,b,c=o;w=list(w)
    if k=='CNOT':w[c]^=w[a]
    elif k=='TOFFOLI':w[c]^=w[a]&w[b]
    else:
        t=w[a]&(w[b]^w[c]);w[b]^=t;w[c]^=t
    return w
C=Counter()
for p in itertools.permutations(range(9)):
    w=I
    for i in p:w=ap(ops[i],w)
    e=sum(bin(x^y).count('1') for x,y in zip(w,T))
    if e<3:
        t=d['terminal']
        for i in reversed(p):t=ap(ops[i],t)
        C[(e,tuple(t))]+=1
print(sorted(C.items()))
for (e,t) in sorted(C):
    if ans(4,list(t)):break
