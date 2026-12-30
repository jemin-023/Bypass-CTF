import sys,json
from collections import Counter
d=json.load(open(sys.argv[1])); P=d['modulus']; N=d['nodes']; a0,v0=d['anchor']
print({k:v for k,v in d.items() if k not in('nodes','readings')}, len(d['readings']))
E={}
for r in d['readings']:
    E[(r['a'],r['b'])]=r['delta']; E[(r['b'],r['a'])]=(-r['delta'])%P
ph={a0:v0}
for n in N:
    if n==a0: continue
    c=Counter()
    c[(v0+E[(a0,n)])%P]+=1
    for k in N:
        if k in (a0,n): continue
        c[(v0+E[(a0,k)]+E[(k,n)])%P]+=1
    ph[n]=c.most_common(1)[0][0]
# refine: vote each node from all others' estimates
for it in range(5):
    new={a0:v0}
    for n in N:
        if n==a0: continue
        c=Counter((ph[k]+E[(k,n)])%P for k in N if k!=n); new[n]=c.most_common(1)[0][0]
    if new==ph: break
    ph=new
bad=sorted(r['id'] for r in d['readings'] if (ph[r['b']]-ph[r['a']])%P!=r['delta'])
print(len(bad))
ans=','.join(str(ph[n]) for n in N)+'|'+','.join(bad); open('/root/w/a19.txt','w').write(ans); print(ans[:200])
