from lib import *
W=D(21)['spectrum']
v=[sum(-w if (x&m).bit_count()&1 else w for m,w in enumerate(W)) for x in range(128)]
print(set(v));f=[int(a<0) for a in v]
ans(21,f) or ans(21,''.join(map(str,f)))
