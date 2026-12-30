from lib import *
s=D(22)['sequence'];i=sum(b<<k for k,b in enumerate(s[:9]))
for m in range(512):
    t=i;o=[]
    for _ in s:o.append(t&1);t=t>>1|((t&m).bit_count()&1)<<8
    if o==s:print(i,m,t);ans(22,[i,m,t])
