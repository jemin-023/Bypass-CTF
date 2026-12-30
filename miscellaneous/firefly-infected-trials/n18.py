from lib import *
c=sorted((sum((x&m).bit_count()%2^b!=y for x,y in D(18)['rows']),[m,b]) for m in range(256) for b in(0,1))
print(c[:2]);ans(18,c[0][1])
