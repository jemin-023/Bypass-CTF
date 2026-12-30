from lib import *
d=D(24);p=[d['B'][a] for a in d['A']];s=set();R=[]
for i in range(len(p)):
    k=0
    while i not in s:s.add(i);i=p[i];k+=1
    if k:R.append(k)
ans(24,sorted(R))
