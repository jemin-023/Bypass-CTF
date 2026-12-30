import sys,json
from collections import Counter
D=sys.argv[1]; L=json.load(open(D+'/left-register.json'))['records']; Rr=json.load(open(D+'/right-register.json'))
cal=Rr['calibration']; R=Rr['records']
tr=[]
for j in range(5):
    best=None
    for i in range(5):
        for s in (1,-1):
            c=Counter(r[j]-s*l[i] for l,r in cal); off,cnt=c.most_common(1)[0]
            if best is None or cnt>best[0]: best=(cnt,i,s,off)
    print(j,best); tr.append(best[1:])
def mapl(sig): return [s*sig[i]+o for i,s,o in tr]
pairs=[]
for l in L:
    m=mapl(l['signature'])
    c=[r['id'] for r in R if sum(a==b for a,b in zip(m,r['signature']))>=4]
    pairs.append((l['id'],c))
assert all(len(c)==1 for _,c in pairs), pairs
assert len(set(c[0] for _,c in pairs))==len(pairs)
ans=','.join('%s:%s'%(a,c[0]) for a,c in sorted(pairs)); print(ans); open('/root/w/a10.txt','w').write(ans)
