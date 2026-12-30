exec(open('s20.py').read().split("St=[(s['id']")[0].split("rc=A[1][1]")[0].replace("print(best[0],len(pts))","pass"))
from lib import *;import itertools;from collections import Counter,defaultdict
A=load(20);rc=A[1][1]['relative-control.json']
SP=[(perm,sg) for perm in itertools.permutations(range(3)) for sg in itertools.product((1,-1),repeat=3)]
pairs=defaultdict(list)
for t in rc['ties']:pairs[(t['a'],t['b'])].append(t)
for (a,b),ts in pairs.items():
  # relative: a_local = s*P*b_local + t (for rational scale ratio use both directions)
  res=[]
  for num in(1,2,3):
   for den in(1,2,3):
    for sp in SP:
      c=Counter()
      for t in ts:
        A_=t['a_local'];B_=t['b_local']
        v=tuple(den*A_[i]-num*sp[1][i]*B_[sp[0][i]] for i in range(3));c[v]+=1
      off,n=c.most_common(1)[0];res.append((n,num,den,sp,off))
  res.sort(key=lambda x:-x[0]);print(a,b,[(r[0],r[1],r[2]) for r in res[:4]])
