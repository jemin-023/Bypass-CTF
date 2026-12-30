import sys;sys.path.insert(0,'/tmp/s')
from k import *
A='/tmp/d/ans.json'
def ans():return json.load(open(A)) if os.path.exists(A) else {}
def show(i,lim=1300,sp=5000):
  o=json.load(open(f'/tmp/d/{i}.json'))
  for x in o:
    print('##',x['record'],'\n',x['specification'][:sp])
    for q in x['observations']:
      s=json.dumps({k:v for k,v in q.items()});print('  >>',len(s),s[:lim])
def save(i,l):
  """record answers for layer i, open i+1"""
  a=ans();a[str(i)]=l;c=['\n'.join(l),'\n'.join('\n'.join(a[k]) for k in sorted(a,key=int))]
  for p in c:
    try:o=op(i+1,p)
    except zlib.error:continue
    json.dump(a,open(A,'w'))
    if isinstance(o,bytes):print('RAW',o);return
    json.dump(o,open(f'/tmp/d/{i+1}.json','w'));print('OPENED',i+1,'mode',c.index(p));show(i+1);return
  print('FAILED',i)
def L(i):return [[q for q in x['observations']] for x in json.load(open(f'/tmp/d/{i}.json'))]
def summ(v,d=0):
  if isinstance(v,dict) and len(v)<40:
    return '{'+', '.join(f'{k}: {summ(x,d+1)}' for k,x in v.items())+'}'
  s=json.dumps(v)
  return s if len(s)<330 else f'<{type(v).__name__} len{len(v)}> '+s[:230]+' ... '+s[-40:]
def show(i,sp=6000):
  for x in json.load(open(f'/tmp/d/{i}.json')):
    print('\n##',x['record'],'\n'+x['specification'][:sp])
    for q in x['observations']:
      print(' >>',list(q),q.get('name'),*(summ(v) for k,v in q.items() if k!='name'))
_old=show
def show(i,sp=6000):
  for x in json.load(open(f'/tmp/d/{i}.json')):
    print('\n##',x['record'],'\n'+x['specification'][:sp])
    O=x['observations'];print(len(O),'observations')
    for q in O[:9]+([O[-1]] if len(O)>9 else []):
      print(' >>',q.get('name'),*(summ(v) for k,v in q.items() if k!='name'))
def msolve(A,b,p):
  """unique solution of square/over system mod p or None; returns particular"""
  n=len(A[0]);R=[list(r)+[z] for r,z in zip(A,b)];k=0
  for c in range(n):
    z=next((i for i in range(k,len(R)) if R[i][c]%p),None)
    if z is None:return None
    R[k],R[z]=R[z],R[k];v=pow(R[k][c],-1,p);R[k]=[q*v%p for q in R[k]]
    for i in range(len(R)):
      if i!=k and R[i][c]%p:
        w=R[i][c];R[i]=[(q-w*u)%p for q,u in zip(R[i],R[k])]
    k+=1
  if any(r[-1]%p for r in R[n:]):return None
  return [R[i][-1] for i in range(n)]
sha=lambda s:hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest()
import random
def rob(E,p,n,mn):
  while 1:
    s=random.sample(E,n);z=msolve([a for a,_ in s],[b for _,b in s],p)
    if z and sum((sum(q*v for q,v in zip(z,a))-b)%p==0 for a,b in E)>=mn:return z
def chk(a,j):print(a[:200],sha(a)==j['answer_sha256']);return a
def psqrt(D,p):
  d=(len(D)-1)//2
  l=next(z for z in range(p) if z*z%p==D[-1]);T=[0]*(d+1);T[d]=l
  for m in range(d-1,-1,-1):
    n=d+m;T[m]=(D[n]-sum(T[i]*T[n-i] for i in range(m+1,d)))*pow(2*l,-1,p)%p
  return T
def twin(W,d,nb,p):
  """W rows (x,u,v)"""
  pw=lambda x,n:[pow(x,i,p) for i in range(n+1)];ev=lambda c,x:sum(v*pow(x,i,p) for i,v in enumerate(c))%p
  S=rob([(pw(x,d),(u+v)%p) for x,u,v in W],p,d+1,len(W)-nb);good=[w for w in W if ev(S,w[0])==(w[1]+w[2])%p];bad=sorted(w[0] for w in W if w not in good)
  P=msolve([pw(x,2*d) for x,_,_ in good],[u*v%p for _,u,v in good],p)
  T=psqrt([(sum(S[i]*S[n-i] for i in range(max(0,n-d),min(d,n)+1))-4*P[n])%p for n in range(2*d+1)],p);h=pow(2,-1,p)
  return sorted([[(a+b)*h%p for a,b in zip(S,T)],[(a-b)*h%p for a,b in zip(S,T)]]),bad
import itertools,collections
def mirrors(ob):
  q={x['name']:x['json'] for x in ob};B,R=q['bench.json'],q['mirrors.json'];lo,hi=B['prime_interval']
  ps=[p for p in range(lo,hi+1) if all(p%d for d in range(2,257)) and sum((a*b+c)%p==r for a,b,c,r in B['register_tests'])>=len(B['register_tests'])-B['register_faults']];print(ps);p=ps[0]
  C=B['tag_calibration'];_,g_,k=max((sum((g_*x+k-y)%p==0 for x,y in C),g_,k) for (x1,y1),(x2,y2) in itertools.combinations(C,2) if (x1-x2)%p for g_ in[(y1-y2)*pow(x1-x2,-1,p)%p] for k in[(y1-g_*x1)%p])
  f,bad=twin([((r['tag']-k)*pow(g_,-1,p)%p,*r['pair']) for r in R['rows']],R['degree'],R['corrupted_pairs'],p);print(len(bad))
  return f'{p},{g_},{k}|'+'|'.join(','.join(map(str,z)) for z in(*f,bad))
