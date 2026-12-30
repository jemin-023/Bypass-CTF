import json,sys
from functools import lru_cache
J=json.load(open('note7.txt'))['evidence'][0]['json']; jobs=J['jobs']; n=len(jobs)
def step(s,j):
    k,jr,mr=s; m,d=jobs[j][k[j]]; e=max(jr[j],mr[m])+d; r=lambda t,i,v:t[:i]+(v,)+t[i+1:]
    return (r(k,j,k[j]+1),r(jr,j,e),r(mr,m,e))
@lru_cache(None)
def best(s):
    o=[best(step(s,j)) for j in range(n) if s[0][j]<len(jobs[j])]
    return min(o) if o else max(s[1])
s=((0,)*n,(0,)*n,(0,)*J['machines']); b=best(s); q=[]
while True:
    c=[j for j in range(n) if s[0][j]<len(jobs[j]) and best(step(s,j))==b]
    if not c: break
    q.append(c[0]); s=step(s,c[0])
a=f"{b}|{','.join(map(str,q))}"; print(a,len(q),best.cache_info().currsize); open('a7.txt','w').write(a)
