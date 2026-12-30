from lib import *
d=D(28);v=d['nodes'];ans(28,[(v[a]^v[b]).bit_count() for a,b in d['edges']])
