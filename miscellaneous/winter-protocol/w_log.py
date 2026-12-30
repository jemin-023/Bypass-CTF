#Last Logbook: Anonymous Media
from g import *
def solve(o):
  q={x['name']:x['json'] for x in o};H=q['headers.json'];F={}
  for m in('amber','obsidian'):
    of=collections.Counter(c['raw']-c['trusted'] for c in H['clock_calibration'] if c['medium']==m).most_common(1)[0][0]
    F[m]=[(f['raw_time']-of,f['fragment']) for f in q[m+'.json']['fragments']]
  V=collections.defaultdict(set)
  for h in H['headers']:
    A,B=({f for t,f in F[m] if abs(t-h['time'])<=2} for m in('amber','obsidian'))
    for a in A:
      p=hashlib.sha256(f"{h['id']}|{h['sequence']}|{h['time']}|{a}".encode())
      for b in B:
        z=p.copy();z.update(f"{b}|{h['parent']}".encode())
        if z.hexdigest()==h['digest']:V[h['digest']].add((h['id'],h['sequence'],h['parent'],a+b))
  cur=H['terminal'];ch=[];print(len(V))
  for s in range(H['records']-1,-1,-1):
    l=[v for v in V[cur] if v[1]==s];assert len(l)==1,(s,l);ch.append(l[0]);cur=l[0][2]
  assert cur==H['genesis'];ch.reverse();return ','.join(c[0] for c in ch)+'|'+sha(''.join(c[3] for c in ch))
