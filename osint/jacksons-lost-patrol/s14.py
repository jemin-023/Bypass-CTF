exec(open('lib.py').read())
J=load(14);O=J[0][0]['json'];Sc=J[1][0]['json'];p=10007
cal=collections.defaultdict(list)
for d_,g,l in O['calibration']:cal[d_].append((g,l))
model={}
for dev,pts in cal.items():
    c=collections.Counter()
    for a in range(2,8):
        for g,l in pts:c[(a,(l-a*g)%p)]+=1
    model[dev],k=c.most_common(1)[0];print(dev,model[dev],k,len(pts))
ev=collections.defaultdict(list)
for dev,e,l in O['logs']:
    a,b=model[dev];g=(l-b)*pow(a,-1,p)%p
    ev[e].append(g)
tm={}
for e,v in ev.items():
    g,k=collections.Counter(v).most_common(1)[0]
    if 1000<=g<=4000 and k>=2:tm[e]=g
    print(e,sorted(v),end='; ')
a1=','.join(sorted(tm,key=tm.get));print('\n',len(tm),a1)
assert hashlib.sha256(a1.encode()).hexdigest()==O['answer_sha256']
jobs=Sc['jobs'];cr=Sc['crews'];n=len(jobs)
opts=[]
for c,cw in enumerate(cr):
    L=[]
    for i,j in itertools.permutations(range(n),2):
        if Sc['fees'][c][i] is None or Sc['fees'][c][j] is None:continue
        it=Sc['initial_travel'][c][i];s1=max(jobs[i]['earliest'],cw['ready']+it);f1=s1+jobs[i]['duration']
        s2=max(jobs[j]['earliest'],f1+Sc['transfer_time'][i][j]);f2=s2+jobs[j]['duration']
        if f1>jobs[i]['latest_finish'] or f2>jobs[j]['latest_finish']:continue
        rig=0
        for k,s,f in ((i,s1,f1),(j,s2,f2)):
            if jobs[k]['equipment']:
                for t in range(s,f):rig|=1<<t
        cost=Sc['fees'][c][i]+Sc['fees'][c][j]+Sc['transfer_fee'][i][j]+it*Sc['travel_charge']
        L.append((cost,(i,j),1<<i|1<<j,rig))
    opts.append(L)
import functools
@functools.lru_cache(None)
def lb(c,mask):
    if c==7:return 0 if mask==(1<<n)-1 else 10**9
    return min((o[0]+lb(c+1,mask|o[2]) for o in opts[c] if not o[2]&mask),default=10**9)
best=[10**9,None]
def rec(c,mask,rig,cost,sel):
    if c==7:
        cand=(cost,sel)
        if cost<best[0] or(cost==best[0] and sel<best[1]):best[:]=cand
        return
    for o in sorted(opts[c],key=lambda o:o[0]):
        if o[2]&mask or o[3]&rig:continue
        v=cost+o[0]+lb(c+1,mask|o[2])
        if v<=best[0]:rec(c+1,mask|o[2],rig|o[3],cost+o[0],sel+[o[1]])
rec(0,0,0,0,[])
a2='|'.join(f"{cr[c]['id']}:{jobs[i]['id']}>{jobs[j]['id']}" for c,(i,j) in enumerate(best[1]))+f'|{best[0]}'
print(a2)
finish(14,[a1,a2])
