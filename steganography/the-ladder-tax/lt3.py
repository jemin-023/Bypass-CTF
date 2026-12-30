import pickle,collections,itertools
V=pickle.load(open('/tmp/lt/V.pkl','rb'));p=43
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
amb={k:[i for i,c in enumerate(v) if len(c)>1] for k,v in C.items()}
print({k:a for k,a in amb.items() if a})
fix=lambda c:[x[0] for x in c]
T={k:sum(fix(C[k])) for k in list(range(1,8))+[44]};print(T)
Tt=T[1]
mom=lambda P,k:sum(P[v]*pow(v,k,p) for v in range(43))%p
P0=fix(C[1]);Py=fix(C[44]);X1=mom(P0,1);Y1=mom(Py,1);X2=mom(P0,2);Y2=mom(Py,2)
P1=fix(C[2]);XY=(mom(P1,2)-X2-Y2)*pow(2,-1,p)%p
for s in range(7):print(s,mom(fix(C[s+1]),1)==(X1+s*Y1)%p,mom(fix(C[s+1]),2)==(X2+2*s*XY+s*s*Y2)%p)
R={}
for k,c in C.items():
  if k<=7 or k==44:R[k]=(k-1 if k<=7 else 'y',fix(c));continue
  sol=[]
  for comb in itertools.product(*c):
    if sum(comb)!=Tt:continue
    for s in range(7,43):
      if mom(comb,1)==(X1+s*Y1)%p and mom(comb,2)==(X2+2*s*XY+s*s*Y2)%p:sol.append((s,comb))
  R[k]=sol
  if len(sol)!=1:print('label',k,len(sol),[x[0] for x in sol])
  else:R[k]=sol[0]
pickle.dump(R,open('/tmp/lt/R.pkl','wb'))
print(sorted(R[k][0] for k in R if isinstance(R[k],tuple) and R[k][0]!='y'))
