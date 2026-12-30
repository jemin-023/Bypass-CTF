import sys;sys.path.insert(0,'/root')
from lib import *
from fractions import Fraction as Fr
import zlib
o=load(5,0,'automaton.json');T=o['transition_cost'];E=o['emission_cost'];O=o['observations'];n=8
V=[0 if j==o['terminal'] else 1e9 for j in range(n)];bk=[V]
for t in range(len(O)-1,0,-1):
    V=[min(T[i][j]+E[j][O[t]]+V[j] for j in range(n)) for i in range(n)];bk.append(V)
bk=bk[::-1];p=o['start'];r='';tot=0
for t,x in enumerate(O):
    c=[T[p][j]+E[j][x]+bk[t][j] for j in range(n)];m=min(c)
    if t==0: tot=m
    p=c.index(m);r+=o['states'][p]
r=f'{tot}|{r}';print(r)
o=load(5,1,'press.json');w=o['weights'];W=sum(w);x=Fr(int(o['tag_hex'],16),2**o['denominator_power']);s=''
for _ in range(o['length']):
    x*=W;a=0
    for ch,k in zip(o['alphabet'],w):
        if x<a+k: s+=ch;x=(x-a)/k;break
        a+=k
print(s,zlib.crc32(s.encode())==o['crc32'])
save(5,[r,s])
