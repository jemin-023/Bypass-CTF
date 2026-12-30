import json,hashlib
from collections import Counter,defaultdict
E={e['name']:e['json'] for e in json.load(open('note2.txt'))['evidence']}
A,H,O=E['amber.json'],E['headers.json'],E['obsidian.json']
c=defaultdict(Counter)
for r in H['clock_calibration']: c[r['medium']][r['raw']-r['trusted']]+=1
print(c); off={k:v.most_common(1)[0][0] for k,v in c.items()}
fa=sorted({(f['raw_time']-off['amber'],f['fragment']) for f in A['fragments']}); fo=sorted({(f['raw_time']-off['obsidian'],f['fragment']) for f in O['fragments']})
by=defaultdict(list)
for h in H['headers']:
    x={f for t,f in fa if abs(t-h['time'])<=2}; y={f for t,f in fo if abs(t-h['time'])<=2}
    for a in x:
        for b in y:
            if hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{a+b}|{h['parent']}".encode()).hexdigest()==h['digest']: by[h['digest']].append((h,a+b))
print('valid',len(by),Counter(len(v) for v in by.values()))
t=H['terminal']; out=[]
while t!=H['genesis']:
    assert len({(h['id'],p) for h,p in by[t]})==1,(t,by[t]); h,p=by[t][0]; out.append((h,p)); t=h['parent']
out.reverse(); assert [h['sequence'] for h,_ in out]==list(range(42))
s=','.join(h['id'] for h,_ in out)+'|'+hashlib.sha256(''.join(p for _,p in out).encode()).hexdigest()
open('a2.txt','w').write(s); print(s)
