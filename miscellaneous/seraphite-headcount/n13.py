from lib import *
from itertools import permutations
J=note(13)['evidence'][0]['json'];n=9
L=[[p.index(j) for j in range(n)] for p in J['left_preferences']];R=[[p.index(j) for j in range(n)] for p in J['right_preferences']]
o=[]
for m in permutations(range(n)):
    if any(L[i][m[k]]<L[i][m[i]] and R[m[k]][i]<R[m[k]][k] for i in range(n) for k in range(n) if i!=k):continue
    o.append((sum(J['costs'][i][m[i]] for i in range(n)),m))
o.sort();print(o);ans(13,f'{o[0][0]}|'+','.join(map(str,o[0][1])))
