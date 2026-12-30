from lib2 import *
d=obs(15,0)[0];W,Hh=d['width'],d['height'];free={(x,y) for x in range(W) for y in range(Hh)}-{tuple(h) for h in d['holes']}
PL={}
for k,c in d['pieces'].items():
    S=set()
    for t in range(8):
        q=[tuple(p) for p in c]
        if t&4:q=[(-x,y) for x,y in q]
        for _ in range(t&3):q=[(-y,x) for x,y in q]
        a=tuple(d['anchors'][k])
        for p in q:
            z=frozenset((x-p[0]+a[0],y-p[1]+a[1]) for x,y in q)
            if z<=free:S.add(z)
    PL[k]=list(S)
print({k:len(v) for k,v in PL.items()});Sol=[]
def go(P,used):
    if not P:
        if set().union(*used.values())==free:Sol.append(dict(used))
        return
    k=min(P,key=lambda k:len(P[k]))
    for z in P[k]:
        Q={a:[y for y in v if not y&z] for a,v in P.items() if a!=k}
        if all(Q.values()):go(Q,{**used,k:z})
go(PL,{});print(len(Sol))
C1=['|'.join(k+':'+','.join(f'{x}.{y}' for x,y in sorted(s[k],key=lambda p:(p[1],p[0]))) for k in sorted(s)) for s in Sol]
O={k:v for q in note2(15)['cases'][1]['observations'] for k,v in [(q['name'],q['json'])]}
c=O['calibration.json'];A=O['instrument-a.json'];B=O['instrument-b.json'];pm=[]
for i in range(8):
    s=Counter(j for q in c['feature_pairs'] for j in range(8) if q['canonical'][j]==q['sensor_b'][i]).most_common(2);print(s,end=' ');pm.append(s[0][0])
assert sorted(pm)==list(range(8));Q=c['quantum'];G=[]
for g in c['gain_options']:
    for b in range(c['bias_bounds'][0],c['bias_bounds'][1]+1):
        e=sum((g*q['level']+b)//Q*Q!=q['reading'] for q in c['gain_calibration'])
        if e<=6:G.append((e,g,b))
print('\n',G)
P=1000003;n=9;R=[[1]+r['features']+[r['reading']] for r in A['rows']];rnd=random.Random(1)
def solve(M):
    M=[[v%P for v in r] for r in M]
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]),None)
        if p is None:return
        M[i],M[p]=M[p],M[i];k=pow(M[i][i],-1,P);a=M[i]=[v*k%P for v in M[i]]
        for r in range(n):
            if r!=i and M[r][i]:f=M[r][i];M[r]=[(x-f*y)%P for x,y in zip(M[r],a)]
    return [r[-1]-P*(r[-1]>P//2) for r in M]
Ms={}
for _ in range(40000):
    s=solve(rnd.sample(R,9))
    if s and max(map(abs,s))<=27 and tuple(s) not in Ms:
        Ms[tuple(s)]=[r['id'] for r,q in zip(A['rows'],R) if sum(a*b for a,b in zip(s,q))!=q[-1]]
        if len([1 for v in Ms.values() if len(v)<=30])>=2:break
C2=[]
for s,bad in Ms.items():
    print(s,len(bad))
    for e,g,b in G:
        rj=[]
        for r in B['rows']:
            v=s[0]+sum(s[1+pm[i]]*f for i,f in enumerate(r['features']))
            if (g*v+b)//Q*Q!=r['reading']:rj.append(r['id'])
        if len(rj)<60:print('  ',g,b,e,len(rj))
        if len(rj)==B['bad_count'] and len(bad)==A['bad_count']:C2.append(','.join(map(str,s))+'|'+','.join(map(str,pm))+f'|{g},{b}|'+','.join(sorted(bad+rj)))
multi(15,C1,C2)
