from lib import *;from collections import Counter;import itertools
A=load(10);L=A[0][1]['left-register.json']['records'];Rr=A[0][1]['right-register.json']
cal=Rr['calibration'];tf=[]
for j in range(5):
  best=(0,)
  for i in range(5):
    for s in(1,-1):
      c=Counter(r[j]-s*l[i] for l,r in cal);o,n=c.most_common(1)[0]
      if n>best[0]:best=(n,i,s,o)
  tf.append(best);print(j,best)
T=lambda v:[s*v[i]+o for _,i,s,o in tf]
m=[]
for l in L:
  tv=T(l['signature']);c=[r['id'] for r in Rr['records'] if sum(a==b for a,b in zip(tv,r['signature']))>=4]
  m.append((l['id'],c))
print([len(c) for _,c in m])
a1=','.join('%s:%s'%(a,c[0]) for a,c in sorted(m));print(a1[:80])
o=A[1][1]['observations.json'];Pr=o['probes'];al=o['alphabet']
for pm in itertools.permutations(range(7)):
  # cipher[q] = sub(plain[pm[q]]) within block
  sub={};ok=True
  for p,c in Pr:
    for b in range(0,len(p),7):
      for q in range(7):
        x,y=p[b+pm[q]],c[b+q]
        if sub.setdefault(x,y)!=y:ok=False;break
      if not ok:break
    if not ok:break
  if ok and len(set(sub.values()))==len(sub):print(pm,len(sub));break
inv={v:k for k,v in sub.items()};t=o['target'];pt=['?']*len(t)
for b in range(0,len(t),7):
  for q in range(7):pt[b+pm[q]]=inv.get(t[b+q],'?')
pt=''.join(pt);print(pt)
a2=pt[:o['length']];print(sha(a2)==o['answer_sha256'])
save(10,[a1,a2])
