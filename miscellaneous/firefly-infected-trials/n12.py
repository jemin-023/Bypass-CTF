from lib import *
d=D(12);v=d['terminal'][:]
for (a,b),s in reversed(list(zip(d['comparators'],d['swap_bits']))):
    if s=='1':v[a],v[b]=v[b],v[a]
w=v[:];o=''
for a,b in d['comparators']:
    s=w[a]>w[b];o+=str(int(s))
    if s:w[a],w[b]=w[b],w[a]
print(o==d['swap_bits'],w==d['terminal']);ans(12,v)
