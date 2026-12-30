# The Reservoir Crossing

**Category:** Miscellaneous · **Points:** 100

## Challenge Overview

> A small group of survivors attempted to cross a flooded reservoir with a limited supply of food and fuel. Their route register contains several plans, measurements and conflicting schedules. Determine which plans could actually have worked, and the register may reveal why the group never reached its destination.

We are given a JSON route register. Flag format: `BYPASS_CTF{...}`.

## Initial Insight

The register holds three planning problems and a sealed notebook. The notebook's key is not stored anywhere. It has to be computed from the correct answers to the three problems.

## Approach (constrained optimisation, chained decryption)

1. Solve the three problems: the best fuel route, the job schedule and the courier assignment.
2. Serialise the three results as compact JSON and hash them. That is the opening token.
3. Open the 21 notebook pages in order. Each of the first 20 is a puzzle whose answer opens the next.

## Key Derivation & Decryption

```
token     = SHA-256(compact JSON of the three register results)
key_n     = SHA-256(previous || salt)
keystream = HMAC-SHA256(key_n, u16be(n) || u32be(counter))   for counter = 0, 1, 2, ...
page_n    = zlib.decompress(base64decode(body_n) XOR keystream)
```

`previous` is the token for page 1 and the previous page's answer afterwards. Each page also stores a SHA-256 of its plaintext, which we checked every time.

## Decryption Script

The code below is the saved solving code, copied byte for byte. Paths such as `/tmp/...` are the ones used while solving.

**[`n0.py`](n0.py)**: solves the three register problems and derives the token

```python
from nb import *
R,D,C=J['register'];n=R['nodes'];Q=[(0,0,0,0)];seen=set();best=None
while Q:
  t,f,b,u=heapq.heappop(Q)
  if (f,b,u) in seen:continue
  seen.add((f,b,u))
  if u==n-1:best=[t,f,b];break
  for a,v,dt,df in R['edges']:
    if a==u and f+df<=R['budget']:heapq.heappush(Q,(t+dt,f+df,b,v))
  if not b and u in R['portals']:
    for v in R['portals']:
      if v!=u:heapq.heappush(Q,(t+4,f,1,v))
m=len(D['durations']);bj=None
for k in range(1<<m):
  t=0;ok=1;pr=0
  for d,i in sorted((D['deadlines'][i],i) for i in range(m) if k>>i&1):
    t+=D['durations'][i];pr+=D['profits'][i]
    if t>d:ok=0;break
  if ok:
    z=(-pr,t,k);bj=z if bj is None or z<bj else bj
c=C['costs'];gr=C['groups'];ba=min((sum(c[i][p[i]] for i in range(8)),p) for p in itertools.permutations(range(8)) if sum(gr[i]==0==gr[p[i]] for i in range(8))==C['quota'])
r=[best,[-bj[0],bj[1],bj[2]],[ba[0],list(ba[1])]];print(r);nsave(0,sha(json.dumps(r,separators=(',',':'))))
```

**[`nb.py`](nb.py)**: opens notebook pages

```python
import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
import base64,hmac,heapq,glob
J=json.load(open('The_Reservoir_Crossing.txt'));NB=J['notebook']
def nop(n,prev):
  pg=NB['pages'][n-1];b=base64.b64decode(pg['body']);k=hashlib.sha256(prev.encode()+bytes.fromhex(NB['salt'])).digest();s=b'';c=0
  while len(s)<len(b):s+=hmac.new(k,struct.pack('>HI',n,c),hashlib.sha256).digest();c+=1
  p=zlib.decompress(bytes(x^y for x,y in zip(b,s)));assert hashlib.sha256(p).hexdigest()==pg['sha256'];return p
def nshow(n):
  p=open(f'/tmp/n/{n}','rb').read()
  try:x=json.loads(p)
  except Exception:print(n,p[:3000]);return
  for a,b in x.items():print('  ',a,':',b if isinstance(b,str) and len(b)<2500 else summ(b))
def nsave(n,ans):
  """ans of page n (0=token)"""
  try:p=nop(n+1,ans)
  except zlib.error:print('FAILED',n,ans[:100]);return False
  open(f'/tmp/n/{n+1}','wb').write(p);open(f'/tmp/n/a{n}','w').write(ans);print('OPENED',n+1);nshow(n+1);return True
def NL(n):return json.load(open(f'/tmp/n/{n}'))
```

**[`n1.py`](n1.py)**: representative solver: route with gates and a permit

```python
from nb import *
def route(j):
  adj=collections.defaultdict(list)
  for e in j['edges']:adj[e[1]].append(e)
  allc=0
  for e in j['edges']:allc|=1<<e[7]
  s=j['nodes'][0];g_=j['nodes'][-1];cps=j['checkpoints'];F=collections.defaultdict(list)
  Q=[(0,0,(s,),'',0,0,-1,0,0,0)];best=None
  while Q:
    c,t,sq,ve,en,rk,lc,mk,st,v=heapq.heappop(Q);u=sq[-1]
    if best and c>best[0]:break
    L=F[u,lc,mk,st,v];
    if any(a[0]<=c and a[1]<=t and a[4]<=en and a[5]<=rk and ((a[0]<c or a[1]<t) and 0 or (a[2],a[3])<=(sq,ve)) for a in L):continue
    if any(a[0]<c and a[1]<=t and a[4]<=en and a[5]<=rk for a in L):continue
    L.append((c,t,sq,ve,en,rk))
    if u==g_:
      if st==2 and v==2 and mk==allc:
        z=(c,t,sq,ve);best=z if best is None or z<best else best
      continue
    for i,_,w,toll,d,e,r,col,p,ph,op in adj[u]:
      dt=t
      while (dt-ph)%p>=op:dt+=1
      nt=dt+d
      if nt>j['deadline'] or en+e>j['energy'] or rk+r>j['risk']:continue
      fee=j['change_fee'] if lc not in(-1,col) else 0
      ns=st+1 if st<2 and w==cps[st] else st
      op_=[(toll,v,ve)]
      if v==1 and col==j['permit_color']:op_.append((max(0,toll-j['permit_discount']),2,i))
      for x,nv,nve in op_:
        if ns==1 and st==0:nv=1
        heapq.heappush(Q,(c+x+fee,nt,sq+(w,),nve,en+e,rk+r,col,mk|1<<col,ns,nv))
  return f"{'>'.join(best[2])}|{best[3]}|{best[0]}|{best[1]}"
if __name__=='__main__':
  a=route(NL(1)['evidence'][0]['json']);print(a);nsave(1,a)
```

Also in the scripts folder:

- [`nauto.py`](nauto.py): chain driver
- [`auto.py`](auto.py): reuses Nocturne Relay solvers

## Puzzle Types

| Puzzle | Method |
|---|---|
| Fuel route, job schedule, courier assignment (register) | exact search |
| Constrained route with gates and permit | priority-queue search with dominance pruning |
| Matching two anonymous registries | structural matching |
| Triangulating a 56-sided plate at least cost | interval dynamic programming |
| Other notes | puzzle types shared with Nocturne Relay |

## Result

All 21 pages opened and every one matched its stored hash. No page states outright why the group never arrived. The flag reads "carry the weight together", which seems to be the hint (our interpretation).

## Flag

`BYPASS_CTF{c4rry_7h3_w319h7_70937h3r}`
