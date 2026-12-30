exec(open('lib.py').read())
J=load(5);P=J[0][0]['json'];n=P['vertices'];C=P['diagonal_cost']
import functools
@functools.lru_cache(None)
def f(i,j):
    if j-i<2: return (0,())
    best=None
    for k in range(i+1,j):
        a,b=f(i,k),f(k,j);c=a[0]+b[0];d=list(a[1]+b[1])
        for x,y in ((i,k),(k,j)):
            if y-x>1 and not(x==0 and y==n-1): c+=C[x][y];d.append((x,y))
        cand=(c,tuple(sorted(d)))
        if best is None or cand<best:best=cand
    return best
cost,d=f(0,n-1);assert len(d)==n-3
a1=f"{cost}|{','.join(f'{x}-{y}' for x,y in d)}"
D=J[1][0]['json'];TE={'ak':'past','um':'present','es':'future'}
def split(u):
    r={}
    for w in u.split():
        role='s' if w.startswith('qu') else 'o' if w.startswith('za') else 'v'
        assert role not in r,u
        r[role]=w if role=='v' else w[2:]
    return r
verbs={};nouns={};sfx=collections.Counter()
for e in D['examples']:
    r=split(e['utterance']);s,sn,v,o,on,t=e['gloss']
    assert TE[r['v'][-2:]]==t,e
    if v!='?': assert verbs.setdefault(r['v'][:-2],v)==v,e
    for form,l,num in ((r['s'],s,sn),(r['o'],o,on)):
        if l!='?': assert nouns.setdefault(form,(l,num))==(l,num),(form,l,num,nouns[form])
bylem=collections.defaultdict(dict)
for f_,(l,num) in nouns.items():bylem[l][num]=f_
print(dict(bylem));print(verbs)
out=[]
for q in D['queries']:
    u=q if isinstance(q,str) else q['utterance'];r=split(u)
    def nn(f_):
        if f_ in nouns:return nouns[f_]
        for l,m in bylem.items():
            if f_.endswith('il') and 'one' in m and m['one']==f_:return (l,'one')
        raise Exception(('unseen',f_,u))
    s,sn=nn(r['s']);o,on=nn(r['o'])
    out.append('-'.join([s,sn,verbs[r['v'][:-2]],o,on,TE[r['v'][-2:]]]))
print(len(out),out[:3])
finish(5,[a1,'|'.join(out)])
