import pickle,collections,numpy as np
V=pickle.load(open('/tmp/lt/V.pkl','rb'));A=pickle.load(open('/tmp/lt/anch.pkl','rb'));p=43;T=58551
S,miss,amb,sol=pickle.load(open('/tmp/lt/sol.pkl','rb'))
def cands(L):
  out=[]
  for i in range(43):
    c=collections.Counter(x[i] for x in L);v,n=c.most_common(1)[0]
    out.append([v] if n>=2 else sorted(c))
  return out
C={k:cands(v) for k,v in V.items()}
d=sol[43*len(miss):];P={}
for k in C:P[k]=[c[0] for c in C[k]]
for (k,i),v in zip(amb,d):P[k][i]=min(C[k][i],key=lambda c:abs(c-v))
W={s:sol[43*j:43*j+43] for j,s in enumerate(miss)}
print({s:np.abs(w-np.round(w)).max() for s,w in W.items()})
M=np.zeros((43,43))
for y in range(43):
  for x in range(43):
    t=sum(P[k][(x+s*y)%p] for s,k in S.items())+sum(W[s][(x+s*y)%p] for s in miss)+P[44][y]-T
    M[y,x]=t/43
print(np.abs(M-np.round(M)).max(),M.min(),M.max())
M=np.round(M).astype(int);print(all(M[y,x]==m for y,x,m in A))
pickle.dump(M,open('/tmp/lt/M.pkl','wb'))
