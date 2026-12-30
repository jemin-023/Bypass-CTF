from lib import *
d=D(15);c=t=0
for v in itertools.product((0,1),repeat=d['variables']):
    if all(any(v[abs(l)-1]==(l>0) for l in C) for C in d['clauses']):
        c+=1;q=1
        for x,w in zip(v,d['true_weights']):q*=w if x else 1
        t+=q
ans(15,[c,t])
