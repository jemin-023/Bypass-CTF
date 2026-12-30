from lib import *
d=D(19);C=d['costs']
ans(19,list(min((sum(c for i,c in enumerate(C) if m>>i&1),m) for m in range(1<<len(C)) if all(any(m>>i&1 for i in g) for g in d['groups']))))
