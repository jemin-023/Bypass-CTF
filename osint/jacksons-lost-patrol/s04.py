exec(open('lib.py').read())
import zlib as Z
J=load(4);D=J[0][0]['json'];ev=D['events'];n=len(ev)
pre=collections.defaultdict(set)
for a,b in D['precedence']:pre[b].add(a)
gid={m:(g,sorted(D['groups'][g]['members']).index(m)+1) for g in range(6) for m in D['groups'][g]['members']}
assert len(gid)==n
# candidate position sets per group
def topo():
    import z3
    s=z3.Solver();P={e:z3.Int(e) for e in ev}
    B={e:[z3.Bool(f'{e}_{i}') for i in range(n)] for e in ev}
    for e in ev:
        s.add(z3.PbEq([(b,1) for b in B[e]],1))
    for i in range(n): s.add(z3.PbEq([(B[e][i],1) for e in ev],1))
    for a,b in D['precedence']:
        for i in range(n): s.add(z3.Implies(B[b][i],z3.Or(B[a][:i]) if i else False))
    for g,G in enumerate(D['groups']):
        m=sorted(G['members'])
        s.add(z3.PbEq([(B[e][i],i) for e in m for i in range(1,n)],G['slot_sum']))
        s.add(z3.PbEq([(B[e][i],i*(r+1)) for r,e in enumerate(m) for i in range(1,n)],G['weighted']))
    cnt=0
    while s.check()==z3.sat:
        M=s.model()
        order=[next(e for e in ev if z3.is_true(M[B[e][i]])) for i in range(n)]
        cnt+=1
        a=','.join(order)
        if Z.crc32(a.encode())==D['order_crc32']:
            print('models tried',cnt);return a
        s.add(z3.Or([z3.Not(B[e][i]) for i,e in enumerate(order)]))
        if cnt%500==0:print(cnt,flush=True)
a1=topo();assert a1
E2=J[1][0]['json'];base=E2['base'];plate={tuple(p) for p in E2['plate']}
res=None
tr=[lambda x,y,a=a,b=b,sw=sw:((b*y if sw else a*x),(a*x if sw else b*y)) for a in(1,-1) for b in(1,-1) for sw in(0,1)]
for f in tr:
  for k in range(2,6):
    T=[(nm,*(k*v for v in f(x,y))) for nm,x,y in base]
    c=collections.Counter((px-x,py-y) for _,x,y in T for px,py in plate)
    (t,m),=c.most_common(1)
    if m>=22:
        names=sorted(nm for nm,x,y in T if (x+t[0],y+t[1]) in plate);print(m,k,t)
        res=','.join(names)
assert hashlib.sha256(res.encode()).hexdigest()==E2['answer_sha256'];print('landmarks verified')
finish(4,[a1,res])
