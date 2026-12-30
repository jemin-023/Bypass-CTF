from lib import *;from collections import Counter,defaultdict
A=load(7);it=A[0][1]['itinerary.json'];C=it['costs'];n=15;pre=it['precedence']
INF=10**9;from functools import lru_cache
need=[0]*n
for a,b in pre:need[b]|=1<<a
@lru_cache(None)
def f(mask,last):
  if mask==(1<<n)-1:return 0 if last==14 else INF
  best=INF
  for j in range(n):
    if mask>>j&1 or C[last][j] is None or (need[j]&mask)!=need[j]:continue
    if j==14 and mask|1<<14!=(1<<n)-1:continue
    best=min(best,C[last][j]+f(mask|1<<j,j))
  return best
opt=f(1,0);path=[0];mask=1
while path[-1]!=14 or mask!=(1<<n)-1:
  l=path[-1]
  for j in range(n):
    if mask>>j&1 or C[l][j] is None or (need[j]&mask)!=need[j]:continue
    if j==14 and mask|1<<14!=(1<<n)-1:continue
    if C[l][j]+f(mask|1<<j,j)==f(mask,l):path.append(j);mask|=1<<j;break
a1='%d|%s'%(opt,','.join(map(str,path)));print(a1);open('a07_1.txt','w').write(a1)
