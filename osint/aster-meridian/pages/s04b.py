from lib import *;import itertools,subprocess
A=load(4);s=A[1][1]['seating.json'];nm=s['names'];C=s['constraints']
a1=open('a04.txt').read().split('\n')[0]
print([k for k in s if k not in('names','constraints')])
for c in C:print(c)
V={'bef':[lambda pa,pb,v:(pa<pb)==bool(v),lambda pa,pb,v:pa<pb,lambda pa,pb,v:pa<pb and pb-pa>v],
   'gap':[lambda d,v:d>=v,lambda d,v:d>v,lambda d,v:d<=v]}
for bi,b in enumerate(V['bef']):
  for gi,g in enumerate(V['gap']):
    def chk(c,pa,pb):
      d=abs(pa-pb);k=c['kind'];v=c['value']
      return {'distance':d==v,'before':b(pa,pb,v),'parity':d%2==v,'gap':g(d,v)}[k]
    sols=[p for p in itertools.permutations(range(10)) if all(chk(c,p[nm.index(c['a'])],p[nm.index(c['b'])]) for c in C)]
    print(bi,gi,len(sols))
    for p in sols[:3]:
      a2=','.join(sorted(nm,key=lambda n:p[nm.index(n)]))
      r=subprocess.run(['python3','un.py','5',a1+'\n'+a2],capture_output=True,text=True).stdout[:30]
      print('  ',a2,r)
