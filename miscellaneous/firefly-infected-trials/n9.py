from lib import *
d=D(9);n=d['variables'];C=d['clauses'];S=[]
occ=[[c for c in C if max(map(abs,c))==i+1] for i in range(n)];fx=dict(d['fixed'])
def go(v):
    i=len(v)
    if i==n:S.append(v);return
    for b in ([fx[i]] if i in fx else (0,1)):
        w=v+[b]
        if all(any(w[abs(l)-1]==(l>0) for l in c) for c in occ[i]):go(w)
go([]);print(len(S))
for s in S:
    if ans(9,s):break
