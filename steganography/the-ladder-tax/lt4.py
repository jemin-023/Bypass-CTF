import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()};T=58551
P={k:np.array([np.mean(c) for c in v]) for k,v in C.items()}
ay=np.array([a[0] for a in A]);ax=np.array([a[1] for a in A]);am=np.array([a[2] for a in A])
R=43*am+T-P[44][ay]-sum(P[s+1][(ax+s*ay)%p] for s in range(7))
R=R-R.mean()
labels=[k for k in P if 8<=k<=43];assign={}
res=R.copy()
for it in range(32):
  best=None
  for L in labels:
    if L in assign:continue
    sc=[]
    for s in range(7,43):
      if s in assign.values():sc.append(np.nan);continue
      f=P[L][(ax+s*ay)%p];f=f-f.mean();sc.append((res@f)/np.sqrt(f@f))
    sc=np.array(sc);sc2=np.where(np.isnan(sc),-1e18,sc);o=np.argsort(sc2)[::-1];marg=sc2[o[0]]-sc2[o[1]] if len(o)>1 else 0
    z=(sc2[o[0]]-np.nanmean(sc))/(np.nanstd(sc)+1e-9)
    if best is None or z>best[0]:best=(z,L,o[0]+7,marg)
  z,L,s,m=best;assign[L]=s;f=P[L][(ax+s*ay)%p];res=res-(f-f.mean())
  print(it,L,s,round(z,2),round(m,1),round(res.std(),1))
pickle.dump(assign,open('/tmp/lt/assign.pkl','wb'))
