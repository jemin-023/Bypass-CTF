from lib import *
d=D(14);P=dict(d['pinned']);n=len(d['inputs'])
def fp(b):
    v=[P.get(i,b) for i in range(n)]
    while 1:
        w=[P[i] if i in P else int((all if o=='AND' else any)(v[j] for j in t)) for i,(t,o) in enumerate(zip(d['inputs'],d['operations']))]
        if w==v:return v
        v=w
ans(14,[fp(0),fp(1)])
