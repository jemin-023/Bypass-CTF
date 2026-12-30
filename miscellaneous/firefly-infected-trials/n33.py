from lib import *
d=D(33)
ans(33,[m for m in range(1<<d['variables']) if all((m>>a^m>>b)&1==v for a,b,v in d['constraints'])])
