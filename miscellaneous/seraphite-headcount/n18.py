from lib import *
from collections import Counter,defaultdict
J=note(18)['evidence'][0]['json'];D=defaultdict(Counter)
for a,b,h in J['replicates']:D[min(a,b),max(a,b)][h]+=1
H={k:c.most_common(1)[0] for k,c in D.items()};print(len(H),Counter(n for _,n in H.values()))
cl=[frozenset([l]) for l in J['leaves']];o=[];ok=True
for h in sorted({h for h,_ in H.values()}):
    P=[k for k,(q,_) in H.items() if q==h]
    a={c for k in P for c in cl if k[0] in c or k[1] in c}
    ok&=len(a)==2; x,y=a; ok&=len(P)==len(x)*len(y)
    cl=[c for c in cl if c not in a]+[x|y];o.append(f'{h}:'+','.join(sorted(x|y)))
print(ok,len(o),len(cl));ans(18,';'.join(o))
