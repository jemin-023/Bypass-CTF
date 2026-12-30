from lib import *;from collections import Counter
A=load(26);M=A[0][1]['phase-mesh.json'];p=M['modulus'];N=M['nodes'];ix={n:i for i,n in enumerate(N)};n=len(N)
d={}
for r in M['readings']:
  a,b=ix[r['a']],ix[r['b']];d[(a,b)]=r['delta'];d[(b,a)]=(-r['delta'])%p
an=ix[M['anchor'][0]];ph=[None]*n;ph[an]=M['anchor'][1]
for v in range(n):
  if v==an:continue
  c=Counter((d[(an,w)]+d[(w,v)])%p for w in range(n) if w not in(an,v));c[d[(an,v)]]+=1
  ph[v]=(ph[an]+c.most_common(1)[0][0])%p
for it in range(3):
  new=[]
  for v in range(n):
    if v==an:new.append(ph[v]);continue
    c=Counter((ph[u]+d[(u,v)])%p for u in range(n) if u!=v);new.append(c.most_common(1)[0][0])
  ph=new
bad=sorted(r['id'] for r in M['readings'] if (ph[ix[r['b']]]-ph[ix[r['a']]])%p!=r['delta'])
print(len(bad),len(M['readings']))
a1=','.join(map(str,ph))+'|'+','.join(bad)
o=A[1][1]['observations.json'];P=o['p'];co=o['coefficients']
roots=[]
for x in range(P):
  v=0
  for c in reversed(co):v=(v*x+c)%P
  if v==0:roots.append(x)
a2=','.join(map(str,roots));print(roots,sha(a2)==o['answer_sha256'])
save(26,[a1,a2])
