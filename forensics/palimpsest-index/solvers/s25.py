import sys;sys.path.insert(0,'/root')
from lib import *
import random
o=load(25,0);A=[f'{x},{y}' for x in range(1,12) for y in range(1,12) if chk(o,f'{x},{y}')];print(A)
o=load(25,1,'projection.json');print({k:v for k,v in o.items() if k!='measurements'},len(o['measurements']))
M=o['measurements'];w,h=o['width'],o['height'];P=100003;base=[]
for i,t in enumerate(o['row_totals']): base.append([int(c//w==i) for c in range(w*h)]+[t])
for i,t in enumerate(o['column_totals']): base.append([int(c%w==i) for c in range(w*h)]+[t])
rnd=random.Random(1);res=[]
for it in range(20000):
    s=rnd.sample(M,min(26,len(M)-7))
    x=gsolve(base+[m['mask']+[m['reading']] for m in s],P)
    if x is None or max(x)>3: continue
    bad=[m['id'] for m in M if sum(a*b for a,b in zip(m['mask'],x))!=m['reading']]
    print(it,len(bad))
    if len(bad)<=7: res.append(''.join(map(str,x))+'|'+','.join(sorted(bad)));break
print(res);trysave(25,[A,res])
