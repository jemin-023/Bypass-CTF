import hashlib, itertools
def solve(j):
    d=j['evidence'][0]['json']; P=d['probes']
    opcs=sorted({i[0] for pr in P for i in pr[1]}|{i[0] for i in d['program']})
    good=[]
    for ms in itertools.product((3,5,7,11),repeat=len(opcs)):
        mp=dict(zip(opcs,ms)); ok=True
        for b0,ins,a0 in P:
            r=list(b0)
            for o,a,b,c in ins:
                m=mp[o]
                if r[b]%m<r[c]%m: r[a]=(r[a]+r[b])&255
                else: r[a]^=r[c]
            if r!=a0: ok=False;break
        if ok: good.append(mp)
    assert len(good)==1, good
    mp=good[0]; r=list(d['terminal'])
    for o,a,b,c in reversed(d['program']):
        m=mp[o]
        if r[b]%m<r[c]%m: r[a]=(r[a]-r[b])&255
        else: r[a]^=r[c]
    a=bytes(r).hex()
    assert hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256']
    return a
