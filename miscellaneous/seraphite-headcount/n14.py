from lib import *
from functools import cache
J=note(14)['evidence'][0]['json'];c=J['costs'];n=len(c);pre=[0]*n
for a,b in J['precedence']:pre[b]|=1<<a
@cache
def f(m,l):
    if m==(1<<n)-1:return (0,())
    b=(10**9,())
    for v in range(n):
        if m>>v&1 or c[l][v] is None or pre[v]&~m or v==n-1 and m!=(1<<n-1)-1:continue
        w,p=f(m|1<<v,v);b=min(b,(w+c[l][v],(v,)+p))
    return b
w,p=f(1,0);ans(14,f'{w}|0,'+','.join(map(str,p)))
