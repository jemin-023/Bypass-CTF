from lib import *;import base64,zlib
A=load(30);fs=A[0][1];cd=fs['card.json'];mp={}
for e in cd['examples']:
  std=base64.b32encode(bytes.fromhex(e['raw'])).decode().rstrip('=')
  for a,b in zip(std,e['encoded']):
    if mp.setdefault(b,a)!=a:print('conflict')
print(len(mp))
recs={}
for r in fs['records.json']:
  if zlib.crc32(r['content'].encode())==r['crc32']:recs[r['order']]=r['content']
s=''.join(mp[c] for i in sorted(recs) for c in recs[i]);s+='='*(-len(s)%8)
data=base64.b32decode(s)[:cd['size']];print(hashlib.sha256(data).hexdigest()==cd['archive_sha256']);a1=data[256:304].decode()
R=A[1][1]['reservoir.json'];print({k:v for k,v in R.items() if k!='edges'})
from ortools.graph.python import min_cost_flow
f=min_cost_flow.SimpleMinCostFlow();E=R['edges']
for e in E:f.add_arc_with_capacity_and_unit_cost(e[1],e[2],e[3],e[4])
amt=[R[k] for k in R if k not in('nodes','edges')][0]
f.set_node_supply(0,amt);f.set_node_supply(R['nodes']-1,-amt)
st=f.solve();print(st==f.OPTIMAL,f.optimal_cost())
fl=sorted((E[i][0],f.flow(i)) for i in range(len(E)) if f.flow(i)>0)
a2='%d|%s'%(f.optimal_cost(),','.join('%s:%d'%x for x in fl));print(a2[:100])
save(30,[a1,a2])
