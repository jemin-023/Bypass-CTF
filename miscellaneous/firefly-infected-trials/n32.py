from lib import *
d=D(32)
ans(32,list(min((sum(w for g,t,w,o in zip(d['groups'],d['thresholds'],d['weights'],d['observed']) if int(sum(m>>i&1 for i in g)>=t)!=o),m) for m in range(1<<d['variables']))))
