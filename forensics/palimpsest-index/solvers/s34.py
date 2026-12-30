import sys;sys.path.insert(0,'/root')
from lib import *
import zlib
o=load(34,0,'inscriptions.json');al=o['alphabet'];L=o['original_length'];res={}
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=[i+1]
        for j,y in enumerate(b): q.append(min(p[j]+(x!=y),p[j+1]+1,q[j]+1))
        p=q
    return p[-1]
for r in o['records']:
    C=sorted(r['copies'],key=len,reverse=True);c=C[0];f=set();B_=set()
    if len(c)==L+1: B_={c[:i]+c[i+1:] for i in range(L+1)}
    else: B_={c[:i]+x+c[i:] for i in range(L) for x in al}
    for b in B_:
        for i in range(L):
            for x in al:
                s=b[:i]+x+b[i+1:]
                if zlib.crc32(s.encode())==r['crc32'] and all(ed(s,k)<=2 for k in C): f.add(s)
    assert len(f)==1,(r['index'],f);res[r['index']]=f.pop()
r1=''.join(res[i] for i in sorted(res));print(len(res),r1)
s=load(34,1,'schedule.json');print({k:(v if len(str(v))<700 else str(v)[:300]) for k,v in s.items() if k!='jobs'})
J=s['jobs'];n=14;O=[]
for c,cr in enumerate(s['crews']):
    L=[]
    for a in range(n):
        if s['fees'][c][a] is None: continue
        st=max(J[a]['earliest'],cr['ready']+s['initial_travel'][c][a]);e=st+J[a]['duration']
        if e>J[a]['latest_finish']: continue
        m1=sum(1<<t for t in range(st,e)) if J[a]['equipment'] else 0
        for b in range(n):
            if b==a or s['fees'][c][b] is None: continue
            s2=max(J[b]['earliest'],e+s['transfer_time'][a][b]);e2=s2+J[b]['duration']
            if e2>J[b]['latest_finish']: continue
            m2=sum(1<<t for t in range(s2,e2)) if J[b]['equipment'] else 0
            L.append((s['fees'][c][a]+s['fees'][c][b]+s['transfer_fee'][a][b]+s['initial_travel'][c][a]*s['travel_charge'],a,b,1<<a|1<<b,m1|m2))
    O.append(sorted(L))
print([len(x) for x in O]);mn=[sum(x[0][0] for x in O[i:]) for i in range(8)]
best=(10**9,)
def go(i,used,rig,c,v):
    global best
    if c+mn[i]>best[0]: return
    if i==7: best=min(best,(c,v));return
    for k,a,b,m,r in O[i]:
        if c+k+mn[i+1]>best[0]: break
        if not m&used and not r&rig: go(i+1,used|m,rig|r,c+k,v+((a,b),))
go(0,0,0,0,());print(best)
r2='|'.join(f"{s['crews'][i]['id']}:{J[a]['id']}>{J[b]['id']}" for i,(a,b) in enumerate(best[1]))+f'|{best[0]}';print(r2);trysave(34,[r1,r2])
