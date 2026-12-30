from lib import *
import numpy as np
J=note(6)['evidence'][0]['json'];I=J['items'];n=len(I)
v=lambda m,f,cc:np.array([m,f]+cc,dtype=np.int64)
V=[v(i['mass'],i['flux'],[int(i['class']==c) for c in range(5)]) for i in I]
T=v(J['total_mass'],J['total_flux'],J['class_counts'])
def sums(Vs):
    a=np.zeros((1,7),np.int64)
    for x in Vs: a=np.concatenate([a,a+x])
    return a
A=sums(V[:n//2]);B=T-sums(V[n//2:])
o=np.argsort(A[:,0],kind='stable');k=A[o,0]
l=np.searchsorted(k,B[:,0]);r=np.searchsorted(k,B[:,0],'right')
sol=[]
for q in np.where(r>l)[0]:
    for z in range(l[q],r[q]):
        if (A[o[z]]==B[q]).all(): m=int(o[z])|int(q)<<(n//2); sol.append(','.join(sorted(I[i]['id'] for i in range(n) if m>>i&1)))
print(sol)
for s in sol: ans(6,s)
