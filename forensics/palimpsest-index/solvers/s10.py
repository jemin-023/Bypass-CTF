import sys;sys.path.insert(0,'/root')
from lib import *
from itertools import permutations
o=load(10,0,'preferences.json');LP,RP,C=o['left_preferences'],o['right_preferences'],o['costs']
lr=[[p.index(i) for i in range(9)] for p in LP];rr=[[p.index(i) for i in range(9)] for p in RP]
best=None;k=0
for m in permutations(range(9)):
    inv=[0]*9
    for i,j in enumerate(m): inv[j]=i
    if all(not(lr[i][j]<lr[i][m[i]] and rr[j][i]<rr[j][inv[j]]) for i in range(9) for j in range(9)):
        k+=1;v=(sum(C[i][m[i]] for i in range(9)),m);best=min(best or v,v)
r=f"{best[0]}|"+','.join(map(str,best[1]));print(k,r)
o=load(10,1,'seating.json');N=o['names'];cs=o['constraints']
from collections import Counter;print(Counter((c['kind'],c['value'] if c['kind']=='before' else '') for c in cs))
S=[]
cs=[(N.index(c['a']),N.index(c['b']),c['kind'],c['value']) for c in cs]
def ok(p,q,k,v):
    d=abs(p-q);return d==v if k=='distance' else p<q if k=='before' else d%2==v if k=='parity' else d>=v
def go(pos):
    i=len(pos)
    if i==10: S.append(pos);return
    for s in range(10):
        if s in pos: continue
        q=pos+[s]
        if all(ok(q[a],q[b],k,v) for a,b,k,v in cs if max(a,b)==i): go(q)
go([]);A=[','.join(sorted(N,key=lambda n:p[N.index(n)])) for p in S];print(A)
trysave(10,[r,A])
