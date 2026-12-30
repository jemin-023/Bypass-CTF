from lib2 import *
N=obs(2,0)[0];P=N['modulus'];rows=[(r['x'],*r['unordered_pair']) for r in N['rows'] if r['unordered_pair']]
exec(open('../vaccine_courier/n1.py').read().split("rnd=")[1].join(['rnd=','']).split('while 1:')[0])
while 1:
    S=interp([(x,(a+b)%P) for x,a,b in rnd.sample(rows,8)])
    good=[r for r in rows if ev(S,r[0])==(r[1]+r[2])%P]
    if len(good)>=20:break
for m in range(128):
    A=interp([(r[0],r[1+(m>>i&1)]) for i,r in enumerate(good[:8])])
    if all(ev(A,x) in(a,b) for x,a,b in good):break
else:raise SystemExit('no')
Bp=[(s-a)%P for s,a in zip(S,A)];bad=sorted(r[0] for r in rows if r not in good);print(len(good),bad)
c1='|'.join(','.join(map(str,v)) for v in(*sorted((A,Bp)),bad))
d=obs(2,1)[0];T=d['transition_cost'];Em=d['emission_cost'];O=d['observations'];n=len(T)
# backward DP then greedy forward for lexicographic tie-break
V=[0 if i==d['terminal'] else 10**9 for i in range(n)];BK=[V]
for o in reversed(O[1:]):
    V=[min(T[i][j]+Em[j][o]+V[j] for j in range(n)) for i in range(n)];BK.append(V)
BK.reverse();s=d['start'];cost=0;p=''
for o,V in zip(O,BK):
    q,j=min((T[s][j]+Em[j][o]+V[j],j) for j in range(n))
    if not p:tot=q
    s=j;p+=d['states'][j]
multi(2,[c1],[f'{tot}|{p}'])
