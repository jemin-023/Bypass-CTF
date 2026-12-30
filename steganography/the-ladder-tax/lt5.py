import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43;T=58551
asg=pickle.load(open('/tmp/lt/assign.pkl','rb'))
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
S={s:k for k,s in asg.items()};S.update({s:s+1 for s in range(7)})
miss=[s for s in range(43) if s not in S];print('missing',miss)
amb=[(k,i) for k in C for i in range(43) if len(C[k][i])>1]
base={k:np.array([c[0] if len(c)==1 else 0 for c in C[k]],float) for k in C}
ncol=43*len(miss)+len(amb);rows=[];rhs=[]
for y,x,m in A:
  r=np.zeros(ncol);val=43*m+T-base[44][y]
  for s,k in S.items():
    v=(x+s*y)%p;val-=base[k][v]
    if (k,v) in amb:r[43*len(miss)+amb.index((k,v))]+=1
  if (44,y) in amb:r[43*len(miss)+amb.index((44,y))]+=1
  for j,s in enumerate(miss):r[43*j+(x+s*y)%p]+=1
  rows.append(r);rhs.append(val)
M=np.array(rows);b=np.array(rhs)
# total constraints for missing views
for j in range(len(miss)):
  r=np.zeros(ncol);r[43*j:43*j+43]=1;rows.append(r);rhs.append(T)
M=np.array(rows);b=np.array(rhs)
sol,res,rk,_=np.linalg.lstsq(M,b,rcond=None);print('rank',rk,ncol,'resid',np.abs(M@sol-b).max())
d=sol[43*len(miss):]
for (k,i),v in zip(amb,d):
  if min(abs(v-c) for c in C[k][i])>0.5:print('amb off',k,i,v,C[k][i])
pickle.dump((S,miss,amb,sol),open('/tmp/lt/sol.pkl','wb'))
