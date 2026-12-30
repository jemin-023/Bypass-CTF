import sys;sys.path.insert(0,'/root')
from lib import *
o=load(2,0);m={(a,c):(b,d) for a,b,c,d in o['probes']};s=0;r=''
for x in o['target']: b,s=m[s,x];r+=str(b)
print(r,chk(o,r))
o=load(2,1);g=[]
for y,p,k in sorted(o['rows']):
    p=[v^k^17 for v in p]
    g+=p[::-1] if y%2 else p
r2=''.join(o['alphabet'][g[i]] for i in o['indices']);print(r2,chk(o,r2))
if chk(o,r2): save(2,[r,r2])
