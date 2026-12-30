from lib import *
d=D(29);s=d['initial'];seen={};t=0
while s not in seen:
    seen[s]=t;t+=1
    s=sum(((s&m).bit_count()&1)<<i for i,m in enumerate(d['masks']))^d['bias']
ans(29,[s,seen[s],t-seen[s]])
