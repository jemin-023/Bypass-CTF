import sys;sys.path.insert(0,'/root')
from lib import *
from collections import defaultdict,Counter
o=load(16,0,'echo-ranges.json');D=defaultdict(Counter)
for a,b,d in o['replicates']: D[frozenset((a,b))][d]+=1
print(Counter(c.most_common(1)[0][1] for c in D.values()),len(D),{k for k in o})
D={k:c.most_common(1)[0][0] for k,c in D.items()}
cl={l:frozenset([l]) for l in o['leaves']};out=[]
for h in sorted(set(D.values())):
    g=[k for k,v in D.items() if v==h];s={cl[x] for k in g for x in k};assert len(s)==2,(h,s)
    n=frozenset().union(*s);x,y=s;assert len(g)==len(x)*len(y)
    for l in n: cl[l]=n
    out.append(f"{h}:{','.join(sorted(n))}")
print(len(out));r=';'.join(out)
o=load(16,1,'budgets.json');print({k:v for k,v in o.items() if k!='items'},len(o['items']))
v,s=knap(o['items'],o[[k for k in o if k!='items'][0]]);r2=f"{v}|"+','.join(s);print(r2);trysave(16,[r,r2])
