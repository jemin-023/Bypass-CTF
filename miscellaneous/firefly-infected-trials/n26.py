from lib import *
d=D(26);n=d['variables'];f=[sum(x&m==m for m in d['monomial_masks'])&1 for x in range(1<<n)]
ans(26,[sum(f[x]!=f[x^1<<i] for x in range(1<<n)) for i in range(n)])
