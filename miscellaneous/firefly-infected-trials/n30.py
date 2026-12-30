from lib import *
d=D(30);n=d['variables'];F=(1<<n)-1;t=f=F;c=0
for x in range(F+1):
    if all(any((x>>abs(l)-1&1)==(l>0) for l in C) for C in d['clauses']):t&=x;f&=~x;c+=1
ans(30,[t,f,c])
