import json
D=json.load(open('note8.txt'))['evidence'][0]['json']; N=D['names']; sols=[]
def ok(p,c):
    a,b,v=p[c['a']],p[c['b']],c['value']; d=abs(a-b)
    return {'distance':d==v,'before':a<b,'parity':d%2==v,'gap':d>=v}[c['kind']]
def go(i,p):
    if i==len(N): sols.append(','.join(sorted(p,key=p.get))); return
    for s in set(range(len(N)))-set(p.values()):
        q={**p,N[i]:s}
        if all(ok(q,c) for c in D['constraints'] if N[i] in(c['a'],c['b']) and c['a'] in q and c['b'] in q): go(i+1,q)
go(0,{}); print(sols)
if len(sols)==1: open('a8.txt','w').write(sols[0])
