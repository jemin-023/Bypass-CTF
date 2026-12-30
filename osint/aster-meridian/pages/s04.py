from lib import *
A=load(4);o=A[0][1]['observations.json']
for sign in(1,-1):
  S={};bad=0
  for st,r,f in o['records']:
    for j in range(16):
      v=f[(j+sign*r)%16];p=(st+j)%101
      if S.setdefault(p,v)!=v:bad+=1
  a1=','.join(str(S.get(i)) for i in o['indices']);print(sign,bad,len(S),sha(a1)==o['answer_sha256'])
  if sha(a1)==o['answer_sha256']:break
s=A[1][1]['seating.json'];nm=s['names'];C=s['constraints']
print({c['kind'] for c in C},len(C))
def chk(c,pa,pb):
  d=abs(pa-pb);k=c['kind'];v=c['value']
  return {'distance':d==v,'before':(pa<pb)==bool(v),'parity':d%2==v,'gap':d>=v}[k]
import itertools
sols=[]
pos={}
def bt(i,usedset):
  if i==len(nm):sols.append(dict(pos));return
  for p in range(10):
    if p in usedset:continue
    pos[nm[i]]=p
    if all(chk(c,pos[c['a']],pos[c['b']]) for c in C if c['a'] in pos and c['b'] in pos and nm[i] in(c['a'],c['b'])):bt(i+1,usedset|{p})
    del pos[nm[i]]
bt(0,set());print(len(sols))
if len(sols)!=1:
  for c in C:
    if c['kind']=='before':print(c)
a2=','.join(sorted(nm,key=lambda n:sols[0][n]));print(a2);save(4,[a1,a2])
