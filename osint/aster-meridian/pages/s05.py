from lib import *;from collections import defaultdict,Counter;from fractions import Fraction as Fr;import itertools,math
A=load(5);c=A[0][1]['parallel-corpus.json']
N=defaultdict(Counter);Vb=defaultdict(Counter);T={'ak':'past','um':'present','es':'future'}
def split(u):
  out=[]
  for w in u.split():
    if w[:2] in('qu','za'):out.append(('n',w[:2],w[2:]))
    else:out.append(('v',w[-2:],w[:-2]))
  return out
for e in c['examples']:
  g=e['gloss'];ws=split(e['utterance'])
  for k,p,s in ws:
    if k=='n':
      noun,num=(g[0],g[1]) if p=='qu' else (g[3],g[4])
      if noun!='?':N[s][(noun,num)]+=1
    else:
      if g[2]!='?':Vb[s][g[2]]+=1
      assert T[p]==g[5],e
amb=[s for s in N if len(N[s])>1]+[s for s in Vb if len(Vb[s])>1];print('ambiguous',amb)
out=[];miss=0
for q in c['queries']:
  g=['?']*6
  for k,p,s in split(q):
    if k=='n':
      r=N[s].most_common(1)[0][0] if s in N else None
      if r is None:miss+=1;print('miss',q,s);continue
      if p=='qu':g[0],g[1]=r
      else:g[3],g[4]=r
    else:g[2]=Vb[s].most_common(1)[0][0];g[5]=T[p]
  out.append('-'.join(g))
a1='|'.join(out);print(a1)
o=A[1][1]['observations.json'];P=defaultdict(list)
for ch,u,l in o['tie_points']:P[ch].append((u,l))
fit={}
for ch,pts in P.items():
  best=(0,)
  for tr in itertools.combinations(pts,3):
    (x1,y1),(x2,y2),(x3,y3)=tr
    try:
      a=Fr(y1,(x1-x2)*(x1-x3))+Fr(y2,(x2-x1)*(x2-x3))+Fr(y3,(x3-x1)*(x3-x2))
    except ZeroDivisionError:continue
    b=Fr(y2-y1,x2-x1)-a*(x1+x2);cc=y1-a*x1*x1-b*x1
    if a<=0 or a.denominator!=1 or b.denominator!=1 or cc.denominator!=1:continue
    n=sum(a*x*x+b*x+cc==y for x,y in pts)
    if n>best[0]:best=(n,int(a),int(b),int(cc))
  fit[ch]=best[1:];print(ch,len(pts),best)
r=[]
for ch,l in o['targets']:
  a,b,cc=fit[ch];D=b*b-4*a*(cc-l);s=math.isqrt(D);sol=[u for u in ((-b+s)//(2*a),(-b-s)//(2*a)) if 0<=u<100000 and a*u*u+b*u+cc==l]
  r.append(sol)
print(r);a2=','.join(str(x[0]) for x in r);print(sha(a2)==o['answer_sha256'])
save(5,[a1,a2])
