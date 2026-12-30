import re,json,itertools
from pysat.formula import IDPool,CNF
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
J=[json.loads(x) for x in re.findall(r'<script type="application/json">(.*?)</script>',open('r02.html').read(),re.S)]
D=J[0][0]['json'];n=D['size']
pool=IDPool();cl=[]
cell=[[pool.id(('c',r,c)) for c in range(n)] for r in range(n)]
def card(lits,k):
    cl.extend(CardEnc.equals(lits,bound=k,vpool=pool,encoding=EncType.seqcounter).clauses)
def line(key,vars_,runs,total):
    card(vars_,total)
    m=len(runs)
    # state (runs completed or in progress j, length l in current run)
    def step(q,b):
        j,l=q
        if b:
            if l==0: return (j+1,1) if j<m else None
            r=runs[j-1]; lim=r if r is not None else total
            return (j,l+1) if l<lim else None
        if l==0: return (j,0)
        r=runs[j-1]
        return (j,0) if r is None or l==r else None
    layers=[{(0,0)}]
    for i in range(n):
        layers.append({t for q in layers[-1] for b in (0,1) if (t:=step(q,b)) is not None})
    S=lambda i,q:pool.id((key,i,q))
    cl.append([S(0,(0,0))])
    for i in range(n+1):
        lits=[S(i,q) for q in layers[i]]
        cl.extend(CardEnc.atmost(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for i in range(n):
        for q in layers[i]:
            for b in (0,1):
                lit=vars_[i] if b else -vars_[i]
                t=step(q,b)
                cl.append([-S(i,q),-lit]+([S(i+1,t)] if t is not None else []))
    for q in layers[n]:
        j,l=q
        if not(j==m and (l==0 or runs[m-1] is None or l==runs[m-1])): cl.append([-S(n,q)])
for r,x in enumerate(D['rows']): line(('r',r),cell[r],x['runs'],x['total'])
for c,x in enumerate(D['columns']): line(('k',c),[cell[r][c] for r in range(n)],x['runs'],x['total'])
h=n//2
for k,(rs,cs) in zip(D['quadrants'],[(range(h),range(h)),(range(h),range(h,n)),(range(h,n),range(h)),(range(h,n),range(h,n))]):
    card([cell[r][c] for r in rs for c in cs],k)
card([cell[i][i] for i in range(n)],D['diagonals'][0])
card([cell[i][n-1-i] for i in range(n)],D['diagonals'][1])
with Solver(name='cd15',bootstrap_with=cl) as s:
    assert s.solve();m=set(s.get_model())
    a1=''.join('1' if cell[r][c] in m else '0' for r in range(n) for c in range(n))
    s.add_clause([-cell[r][c] if cell[r][c] in m else cell[r][c] for r in range(n) for c in range(n)])
    print('nonogram unique',not s.solve())
B=J[1][0]['json'];I=B['items'];bud=B['budgets']
import functools
def half(items):
    out=[((0,0,0),0,())]
    for it in items:
        out+=[(tuple(a+b for a,b in zip(c,it['costs'])),v+it['value'],ids+(it['id'],)) for c,v,ids in out if all(a+b<=u for a,b,u in zip(c,it['costs'],bud))]
    return out
A=half(I[:12]);Bh=sorted(half(I[12:]),key=lambda t:-t[1])
best=(0,[])
for c,v,ids in A:
    for c2,v2,ids2 in Bh:
        if v+v2<best[0]:break
        if all(a+b<=u for a,b,u in zip(c,c2,bud)):
            s=sorted(ids+ids2)
            if v+v2>best[0] or s<best[1]: best=(v+v2,s)
ans=a1+'\n'+f"{best[0]}|{','.join(best[1])}"
open('a02.txt','w').write(ans);print(ans[576:])
exec(open('chain.py').read())
s=dec(3,ans);open('r03.html','w').write(s);print(len(s));print(s)
