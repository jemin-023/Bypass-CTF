from lib import *
from collections import defaultdict
J=note(16)['evidence'][0]['json'];W=J['weights'];n=34
def sums(I):
    a=[(0,0,0,0)]
    for i in I:a+=[(w+W[i],c+(i+1)**3,k+1,m|1<<i) for w,c,k,m in a]
    return a
D=defaultdict(list)
for w,c,k,m in sums(range(17)):D[w,c,k].append(m)
S=[]
for w,c,k,m in sums(range(17,34)):
    for q in D.get((J['sum']-w,J['check']-c,15-k),()):S.append(','.join(str(i) for i in range(n) if (m|q)>>i&1))
print(len(S),S[:5])
for s in S:
    if hashlib.sha256(s.encode()).hexdigest()==J['answer_sha256']:print('sha ok');ans(16,s)
