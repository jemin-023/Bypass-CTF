from lib import *;import numpy as np,random;from collections import Counter
A=load(9);n=A[0][1]['network.json'];V=n['nodes'];N=len(V)
perm=[]
for s in range(N):
  c=Counter()
  for inp,ex in n['label_calibration']:
    if ex[s] in inp:c[inp.index(ex[s])]+=1
  perm.append(c.most_common(1)[0][0])
print(perm,len(set(perm)))
P=np.array([t['probe'] for t in n['probe_tests']]);Mz=np.array([t['measured'] for t in n['probe_tests']])
adj=np.zeros((N,N),int)
for s in range(N):
  v=perm[s];y=Mz[:,s];idx=np.arange(len(y))
  for it in range(10):
    c,*_=np.linalg.lstsq(P[idx],y[idx],rcond=None)
    r=abs(P@c-y);idx=np.argsort(r)[:len(y)-6-max(0,6-it)]
  b=(np.round(c)).astype(int);bad=(P@b!=y).sum()
  print(s,v,bad,np.where(b)[0].tolist(),b[v])
  adj[v]=b
print('sym',(adj==adj.T).all(),set(adj.flatten()))
E=sorted('%s>%s'%(V[i],V[j]) for i in range(N) for j in range(i+1,N) if adj[i,j])
a1=','.join(E)+'|'+','.join(map(str,perm))
o=A[1][1]['observations.json'];C=o['constraints']
labs=sorted({x for a,b,_ in C for x in(a,b)});best=(0,)
for _ in range(3000):
  random.shuffle(C);par={l:(l,0) for l in labs}
  def find(x):
    p,o_=par[x]
    if p==x:return x,0
    r,o2=find(p);par[x]=(r,o_+o2);return r,o_+o2
  for a,b,d in C:  # pos b - pos a = d
    ra,oa=find(a);rb,ob=find(b)
    if ra!=rb:par[rb]=(ra,oa+d-ob)
  pos={l:find(l)[1] for l in labs}
  k=sum(pos[b]-pos[a]==d for a,b,d in C)
  if k>best[0]:best=(k,pos)
print(len(C),best[0])
pos=best[1]
for sgn in(1,-1):
  a2=','.join(sorted(labs,key=lambda l:sgn*pos[l]));print(sgn,sha(a2)==o['answer_sha256'])
  if sha(a2)==o['answer_sha256']:break
save(9,[a1,a2])
