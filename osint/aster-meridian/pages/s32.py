from lib import *;from collections import Counter,defaultdict;import itertools
A=load(32);E=A[0][1]['echo-ranges.json'];Lv=E['leaves'];c=defaultdict(Counter)
for a,b,v in E['replicates']:c[tuple(sorted((a,b)))][v]+=1
D={k:v.most_common(1)[0] for k,v in c.items()};print(Counter(n for _,n in D.values()),len(D))
D={k:v[0] for k,v in D.items()}
cl={l:frozenset([l]) for l in Lv};out=[]
# agglomerate by height: union pairs in increasing height
pairs=sorted(D.items(),key=lambda x:x[1]);par={l:l for l in Lv}
def f(x):
  while par[x]!=x:x=par[x]
  return x
mem={l:{l} for l in Lv}
for (a,b),h in pairs:
  ra,rb=f(a),f(b)
  if ra!=rb:
    par[rb]=ra;mem[ra]|=mem[rb];out.append((h,sorted(mem[ra])))
print(len(out),len({h for h,_ in out}))
# verify ultrametric
ok=all(D[k]==next(h for h,m in out if k[0] in m and k[1] in m) for k in D);print('ultra',ok)
a1=';'.join('%d:%s'%(h,','.join(m)) for h,m in out)
P=A[1][1]['partition.json'];n=P['vertices'];best=None
for comb in itertools.combinations(range(1,n),P['left_size']-1):
  L=set((0,)+comb)
  if any(sum(v in L for v in q['vertices'])!=q['left_count'] for q in P['quotas']):continue
  cost=sum(w for a,b,w in P['edges'] if (a in L)!=(b in L))
  if best is None or cost<best[0]:best=(cost,sorted(L))
a2='%d|%s'%(best[0],','.join(map(str,best[1])));print(a2)
save(32,[a1,a2])
