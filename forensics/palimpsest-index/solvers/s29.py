import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter,defaultdict
from itertools import permutations,product,combinations
import random
rc=load(29,0,'relative-control.json');br=load(29,0,'beacon-ranges.json')
print({k:v for k,v in rc.items() if k!='ties'},Counter(t['a']+t['b'] for t in rc['ties']));print({k:v for k,v in br.items() if k!='stations'},len(br['stations']))
nw=load(29,1,'network.json')
for k,v in nw.items(): print(k,type(v).__name__,len(v) if hasattr(v,'__len__') else v,str(v)[:200])
import numpy as np
ops=[]
for p in permutations(range(3)):
    for s in product((1,-1),repeat=3):
        M=np.zeros((3,3),int)
        for i in range(3): M[i,p[i]]=s[i]
        ops.append(M)
TR={'F0':(np.eye(3,dtype=int),np.zeros(3,int))}
ap=lambda f,x:TR[f][0]@np.array(x)+TR[f][1]
while len(TR)<5:
    for f in rc['frames']:
        if f in TR: continue
        L=[(t['b_local'],ap(t['a'],t['a_local'])) for t in rc['ties'] if t['b']==f and t['a'] in TR]+[(t['a_local'],ap(t['b'],t['b_local'])) for t in rc['ties'] if t['a']==f and t['b'] in TR]
        if not L: continue
        X=np.array([l for l,_ in L]);Y=np.array([g for _,g in L]);b=None
        for M in ops:
            for s in rc['scales']:
                c,k=Counter(map(tuple,Y-s*X@M.T)).most_common(1)[0]
                if b is None or k>b[0]: b=(k,s*M,np.array(c))
        print(f,b[0],len(L));TR[f]=b[1:]
badt=sorted(t['id'] for t in rc['ties'] if any(ap(t['a'],t['a_local'])!=ap(t['b'],t['b_local'])));print(len(badt),badt)
ST=[(s['id'],ap(s['frame'],s['local']),s['squared_range']) for s in br['stations']];rnd=random.Random(5);C=Counter()
import fractions
for _ in range(40000):
    q=rnd.sample(ST,4);p0,r0=q[0][1],q[0][2]
    A=np.array([2*(x[1]-p0) for x in q[1:]],dtype=object);bb=[int(r0-x[2]+x[1]@x[1]-p0@p0) for x in q[1:]]
    M=[[int(v) for v in r] for r in A]
    det=lambda m:m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
    D=det(M)
    if not D: continue
    x=[]
    for c in range(3):
        m=[r[:] for r in M]
        for i in range(3): m[i][c]=bb[i]
        n=det(m)
        if n%D: break
        x.append(n//D)
    if len(x)==3: C[tuple(x)]+=1
r1=[]
for b,_ in C.most_common(6):
    bad=sorted(i for i,p,r in ST if sum((int(a)-c)**2 for a,c in zip(p,b))!=r);print(b,_,35-len(bad))
    if 35-len(bad)==br['genuine_ranges'] and all(br['bounds'][0]<=v<=br['bounds'][1] for v in b): r1.append(','.join(map(str,b))+'|'+','.join(badt)+'|'+','.join(bad))
print(r1)
N=25;P=100003
perm=[max(range(N),key=lambda j:sum(a[j]==b[i] for a,b in nw['label_calibration'])) for i in range(N)];print(perm,len(set(perm)))
adj={}
for i in range(N):
    T=[(t['probe'],t['measured'][i]) for t in nw['probe_tests']]
    while 1:
        x=gsolve([a+[b] for a,b in rnd.sample(T,27)],P)
        if x and max(x)<=1 and sum(sum(p for p,q in zip(a,x) if q)==b for a,b in T)>=69: break
    adj[perm[i]]=x
assert all(adj[i][j]==adj[j][i] and not adj[i][i] for i in range(N) for j in range(N))
r2=','.join(f"{nw['nodes'][i]}>{nw['nodes'][j]}" for i in range(N) for j in range(i+1,N) if adj[i][j])+'|'+','.join(map(str,perm));print(r2)
trysave(29,[r1,r2])
