from lib import *
import numpy as np
from collections import Counter
J=note(9)['evidence'][0]['json'];n=25
P=[Counter(a.index(b[j]) for a,b in J['label_calibration'] if b[j] in a).most_common(1)[0] for j in range(n)];print(P)
pm=[p for p,_ in P];assert sorted(pm)==list(range(n))
X=np.array([t['probe'] for t in J['probe_tests']],float);Y=np.array([t['measured'] for t in J['probe_tests']],float)
rng=np.random.default_rng(0);A=np.zeros((n,n),int);todo=set(range(n))
while todo:
    k=rng.choice(75,n,replace=False)
    if abs(np.linalg.det(X[k]))<1: continue
    W=np.linalg.solve(X[k],Y[k])
    for j in list(todo):
        w=np.round(W[:,j])
        if abs(W[:,j]-w).max()<1e-6 and set(w)<={0,1}:
            b=(X@w!=Y[:,j]).sum()
            if b<=6: A[pm[j]]=w;todo.discard(j)
print((A==A.T).all(),A.trace(),A.sum()//2)
N=J['nodes'];ans(9,','.join(f'{N[i]}>{N[j]}' for i in range(n) for j in range(i+1,n) if A[i,j])+'|'+','.join(map(str,pm)))
