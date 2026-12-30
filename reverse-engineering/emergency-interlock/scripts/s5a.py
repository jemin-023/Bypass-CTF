import json
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note5.json'))['evidence']}
c=E['compound-traces.json'];T=c['traces']
print({k:v for k,v in c.items() if k!='traces'},Counter(len(t['inputs']) for t in T))
out=defaultdict(Counter)
for t in T:out[t['start'],t['inputs'][0]][t['outputs'][0]]+=1
print(len(out),[k for k,v in out.items() if len(v)>1])
O={k:v.most_common(1)[0][0] for k,v in out.items()}
for s in c['states']:print(s,[O.get((s,i)) for i in 'ABCD'])
g=defaultdict(list)
for t in T:g[t['start'],t['inputs']].append((tuple(t['outputs']),t['end']))
print(len(g),Counter(len(v) for v in g.values()));
for k in sorted(g)[:12]:print(k,Counter(g[k]))
print(Counter(len(k[1]) for k in g))
