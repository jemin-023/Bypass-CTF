import hashlib, itertools
M=0xffff
N=['XOR','ADD','ROT','SWAP','MIX','MUL','ANDXOR']
def ap(op,r,a,b,inv=False):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+(-b if inv else b))&M
    elif op=='ROT':
        k=b%16
        if inv: k=(16-k)%16
        r[a]=((r[a]<<k)|(r[a]>>(16-k)))&M
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+(-r[b] if inv else r[b]))&M
    elif op=='MUL': m=2*b+1; r[a]=(r[a]*(pow(m,-1,65536) if inv else m))&M
    elif op=='ANDXOR': r[a]^=r[b]&0xfff0
def solve(j):
    d=j['evidence'][0]['json']; P=d['probes']
    opcs=sorted({i[0] for pr in P for i in pr[1]}|{i[0] for i in d['program']}); assert len(opcs)==7
    good=[]
    for perm in itertools.permutations(N):
        mp=dict(zip(opcs,perm)); ok=True
        for b,ins,a in P:
            r=list(b)
            for o,x,y in ins:
                if x==y and mp[o] in('SWAP','MIX','ANDXOR'): pass
                ap(mp[o],r,x,y)
            if r!=a: ok=False; break
        if ok: good.append(mp)
    assert len(good)==1,len(good)
    mp=good[0]; r=list(d['terminal'])
    for o,x,y in reversed(d['program']):
        assert not (x==y and mp[o] in ('MIX','ANDXOR'))
        ap(mp[o],r,x,y,True)
    a=','.join(map(str,r))
    assert hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256']
    return a
