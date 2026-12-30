from lib import *
from itertools import combinations
J=note(11)['evidence'][0]['json'];best=[]
Q=[(sum(1<<v for v in q['vertices']),q['left_count']) for q in J['quotas']]
for c in combinations(range(1,22),10):
    m=1
    for v in c:m|=1<<v
    if any((m&q).bit_count()!=k for q,k in Q):continue
    best.append((sum(w for a,b,w in J['edges'] if (m>>a^m>>b)&1),(0,)+c))
best.sort();print(len(best),best[:3]);w,c=best[0]
ans(11,f'{w}|'+','.join(map(str,c)))
