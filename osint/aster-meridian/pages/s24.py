from lib import *;import itertools,random;from collections import Counter
from fractions import Fraction as Fr
A=load(24);cp=A[0][1]['control-points.json'];sv=A[0][1]['surveys.json']
SP=[(perm,sg) for perm in itertools.permutations(range(2)) for sg in itertools.product((1,-1),repeat=2)]
T={};bad=[]
for f in sorted({t['frame'] for t in cp['ties']}):
  ts=[t for t in cp['ties'] if t['frame']==f];best=(0,)
  for s in cp['scales']:
    for sp in SP:
      c=Counter(tuple(t['global'][i]-s*sp[1][i]*t['local'][sp[0][i]] for i in range(2)) for t in ts)
      off,n=c.most_common(1)[0]
      if n>best[0]:best=(n,(s,sp,off))
  T[f]=best[1];print(f,best,len(ts))
app=lambda T,v:tuple(T[0]*T[1][1][i]*v[T[1][0][i]]+T[2][i] for i in range(2))
bad=sorted(t['id'] for t in cp['ties'] if app(T[t['frame']],t['local'])!=tuple(t['global']))
St=[(s['id'],app(T[s['frame']],s['local']),s['square_range']) for s in sv['stations']]
def tri(S):
  (_,g0,r0)=S[0];rows=[[2*(g[k]-g0[k]) for k in range(2)]+[(g[0]**2+g[1]**2-r)-(g0[0]**2+g0[1]**2-r0)] for _,g,r in S[1:]]
  (a,b,e),(c,d,f)=rows;det=a*d-b*c
  if det==0:return None
  x=Fr(e*d-b*f,det);y=Fr(a*f-e*c,det)
  return (int(x),int(y)) if x.denominator==1 and y.denominator==1 else None
cand=Counter()
for _ in range(5000):
  B=tri(random.sample(St,3))
  if B:cand[B]+=1
res=sorted(((sum((g[0]-B[0])**2+(g[1]-B[1])**2==r for _,g,r in St),B) for B,_ in cand.most_common(20)),reverse=True);print(res[:4])
B=[b for n,b in res if n==19 and all(abs(v)<=2048 for v in b)][0]
badr=sorted(i for i,g,r in St if (g[0]-B[0])**2+(g[1]-B[1])**2!=r)
a1='%d,%d|%s|%s'%(*B,','.join(bad),','.join(badr));print(a1)
au=A[1][1]['automaton.json'];tc,ec,obs=au['transition_cost'],au['emission_cost'],au['observations'];S=len(au['states']);n=len(obs)
INF=10**9;D=[[INF]*S for _ in range(n)]
for j in range(S):D[n-1][j]=0 if j==au['terminal'] else INF
for t in range(n-2,-1,-1):
  for j in range(S):D[t][j]=min(tc[j][k]+ec[k][obs[t+1]]+D[t+1][k] for k in range(S))
tot=min(tc[au['start']][j]+ec[j][obs[0]]+D[0][j] for j in range(S))
path=[];prev=au['start'];rem=tot
for t in range(n):
  for j in range(S):
    c=tc[prev][j]+ec[j][obs[t]]+D[t][j]
    if c==rem:path.append(j);rem-=tc[prev][j]+ec[j][obs[t]];prev=j;break
a2='%d|%s'%(tot,''.join(au['states'][j] for j in path));print(a2[:80])
save(24,[a1,a2])
