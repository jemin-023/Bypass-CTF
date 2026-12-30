from lib import *
from math import isqrt
from collections import Counter
E={}
for e in note(17)['evidence']:E.update(e['json'])
M={};bad=[]
for f in 'ABC':
    T=[t for t in E['ties'] if t['frame']==f];r=[]
    for p in((0,1),(1,0)):
        for a in(1,-1):
            for b in(1,-1):
                for s in E['scales']:
                    g=lambda q:(a*s*q[p[0]],b*s*q[p[1]])
                    c=Counter((t['global'][0]-g(t['local'])[0],t['global'][1]-g(t['local'])[1]) for t in T)
                    o,n=c.most_common(1)[0];r.append((n,p,a*s,b*s,o))
    r.sort(reverse=True);print(f,len(T),r[:3]);n,p,a,b,o=r[0]
    M[f]=lambda q,p=p,a=a,b=b,o=o:(a*q[p[0]]+o[0],b*q[p[1]]+o[1])
    bad+=[t['id'] for t in T if M[f](t['local'])!=tuple(t['global'])]
S=[(s['id'],*M[s['frame']](s['local']),s['square_range']) for s in E['stations']]
C=Counter();L=E['limit']
for i,X,Y,d in S:
    for x in range(-L,L+1):
        k=d-(x-X)**2
        if k<0:continue
        q=isqrt(k)
        if q*q==k:
            for y in {Y+q,Y-q}:
                if abs(y)<=L:C[x,y]+=1
print(C.most_common(4))
for (x,y),n in C.items():
    if n==E['valid_ranges']:
        ans(17,f'{x},{y}|'+','.join(sorted(bad))+'|'+','.join(sorted(i for i,X,Y,d in S if (x-X)**2+(y-Y)**2!=d)))
