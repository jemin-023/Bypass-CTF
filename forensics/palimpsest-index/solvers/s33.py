import sys;sys.path.insert(0,'/root')
from lib import *
import random
from collections import Counter,defaultdict
c=load(33,0,'captures.json');k=load(33,0,'channel-calibration.json');print({a:b for a,b in c.items() if a!='records'},{a:b for a,b in k.items() if a!='channels'},len(c['records']))
R={}
cp={r['channel']:r['captured'] for r in c['records']}
for ch in k['channels']:
    p=ch['modulus'];T=ch['test_vectors'];b=(0,)
    for i in range(len(T)):
        for j in range(i):
            d=(T[i][0]-T[j][0])%p
            if d: g=(T[i][1]-T[j][1])*pow(d,-1,p)%p;h=(T[i][1]-g*T[i][0])%p;b=max(b,(sum((g*x+h-y)%p==0 for x,y in T),g,h))
    assert b[0]==len(T)-2;R[ch['channel']]=((cp[ch['channel']]-b[2])*pow(b[1],-1,p)%p,p)
rnd=random.Random(1);a=None
while a is None:
    x=0;M=1
    for q in rnd.sample(sorted(R),18 if len(R)>=23 else 16):
        r,p=R[q];x+=M*((r-x)*pow(M,-1,p)%p);M*=p
    if x<1<<150:
        bad=sorted(q for q,(r,p) in R.items() if x%p!=r);print(x,bad);sh=[v for kk,v in c.items() if 'sha' in kk];print(sh==[hashlib.sha256(x.to_bytes(19,'big')).hexdigest()]);a=f"{x}|{','.join(bad)}"
o=load(33,1,'clock-register.json');print({a:(b if len(str(b))<300 else (len(b),b[:3])) for a,b in o.items()})
D=defaultdict(list)
for t in o['calibration']: D[t['device']].append((t['reference'],t['raw']))
P={}
for d in sorted(D):
    s=[]
    for g in o['gain_options']:
        for pr in range(o['step_period_bounds'][0],o['step_period_bounds'][1]+1):
            b,n=Counter(y-g*t-t//pr for t,y in D[d]).most_common(1)[0];s.append((n,g,b,pr))
    s.sort(reverse=True);print(d,s[:2],len(D[d]));P[d]=s[0][1:]
ev=[]
for e in o['events']:
    g,b,pr=P[e['device']];y=e['raw'];t0=int((y-b)/(g+1/pr));t=[t for t in range(t0-5,t0+6) if g*t+b+t//pr==y];assert len(t)==1;ev.append((t[0],e['id']))
assert len({t for t,_ in ev})==len(ev)
r2=','.join(i for _,i in sorted(ev))+'|'+';'.join(f"{d}:{','.join(map(str,P[d]))}" for d in sorted(P));trysave(33,[a,r2])
