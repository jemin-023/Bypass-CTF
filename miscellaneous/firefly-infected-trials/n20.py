from lib import *
d=D(20);C=d['weights']
s,m=max((sum(c for i,c in enumerate(C) if m>>i&1),-m) for m in range(1<<len(C)) if not any(m>>a&1 and m>>b&1 for a,b in d['pairs']))
ans(20,[s,-m])
