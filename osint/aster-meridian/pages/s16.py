from lib import *;import zlib;from collections import defaultdict
A=load(16);o=A[0][1]['observations.json'];w=o['weights'];n=34;h=17
def half(off):
  d=[]
  for m in range(1<<h):
    s=c=k=0
    for i in range(h):
      if m>>i&1:s+=w[off+i];c+=(off+i+1)**3;k+=1
    d.append((k,c,s,m))
  return d
L=half(0);R=defaultdict(list)
for k,c,s,m in half(h):R[(k,c,s)].append(m)
sols=[]
for k,c,s,m in L:
  for m2 in R.get((15-k,o['check']-c,o['sum']-s),[]):sols.append(m|m2<<h)
print(len(sols));a1=','.join(str(i) for i in range(n) if sols[0]>>i&1);print(sha(a1)==o['answer_sha256'])
I=A[1][1]['inscriptions.json'];al=I['alphabet'];Ln=I['original_length']
def ed(a,b):
  pr=list(range(len(b)+1))
  for i,x in enumerate(a,1):
    cu=[i]
    for j,y in enumerate(b,1):cu.append(min(pr[j]+1,cu[-1]+1,pr[j-1]+(x!=y)))
    pr=cu
  return pr[-1]
res={}
for r in I['records']:
  cand=set()
  for cp in r['copies']:
    if len(cp)!=Ln+1:continue
    for d in range(len(cp)):
      base=cp[:d]+cp[d+1:]
      for i in range(Ln):
        for ch in al:
          s=base[:i]+ch+base[i+1:]
          if zlib.crc32(s.encode())==r['crc32']:cand.add(s)
    if cand:break
  good=[s for s in cand if all(ed(s,cp)<=2 for cp in r['copies'])]
  print(r['index'],len(cand),good);res[r['index']]=good[0]
a2=''.join(res[i] for i in sorted(res));save(16,[a1,a2])
