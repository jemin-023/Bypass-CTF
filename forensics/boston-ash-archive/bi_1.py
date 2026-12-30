#Phase Mesh
import json,collections
def solve(j):
  p=j['modulus'];N=j['nodes'];a0,v0=j['anchor'];E=j['readings']
  adj=collections.defaultdict(list)
  for e in E:adj[e['a']].append((e['b'],e['delta']));adj[e['b']].append((e['a'],-e['delta']))
  ph={a0:v0}
  for b,d in adj[a0]:ph[b]=(v0+d)%p
  for _ in range(20):
    nw={a0:v0}
    for v in N:
      if v==a0:continue
      c=collections.Counter((ph[u]-d)%p for u,d in adj[v] if u in ph);nw[v]=c.most_common(1)[0][0]
    if nw==ph:break
    ph=nw
  bad=sorted(e['id'] for e in E if (ph[e['b']]-ph[e['a']])%p!=e['delta'])
  #print('faults',len(bad),j.get('faults'))
  return ','.join(str(ph[v]) for v in N)+'|'+','.join(bad)
