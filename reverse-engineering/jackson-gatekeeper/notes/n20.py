import itertools, hashlib
from collections import Counter
OPS=['XOR','ADD','ROT','SWAP']
def ap(op,r,a,b,c,inv=False):
    if op=='XOR': assert a not in(b,c) or b==c; r[a]^=r[b]^r[c]
    elif op=='ADD': assert a not in(b,c); r[a]=(r[a]+(-1 if inv else 1)*(r[b]-r[c]))&255
    elif op=='ROT':
        assert a!=b; k=r[b]&7
        if inv: k=(8-k)%8
        r[a]=((r[a]<<k)|(r[a]>>(8-k)))&255
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
def solve(j):
    d=j['evidence'][0]['json']; asm=d['assembly']
    best=None
    for order in itertools.permutations(range(4)):
        masks=[Counter(ph[k]^lg[order[k]] for lg,ph in asm).most_common(1)[0][0] for k in range(4)]
        bad=sum(any(ph[k]^masks[k]!=lg[order[k]] for k in range(4)) for lg,ph in asm)
        if best is None or bad<best[0]: best=(bad,order,masks)
    bad,order,masks=best; assert bad==7, best
    def un(ph):
        l=[0]*4
        for k in range(4): l[order[k]]=ph[k]^masks[k]
        return l
    tr=[(b,[un(i) for i in ins],a) for b,ins,a in d['traces']]
    prog=[un(i) for i in d['program']]
    opcs=sorted({i[0] for _,ins,_ in tr for i in ins}|{i[0] for i in prog})
    good=[]
    for p in itertools.permutations(OPS,len(opcs)):
        mp=dict(zip(opcs,p)); ok=True
        for b,ins,a in tr:
            r=list(b)
            try:
                for o,x,y,z in ins: ap(mp[o],r,x%16,y%16,z%16)
            except AssertionError: ok=False;break
            if r!=a: ok=False;break
        if ok: good.append(mp)
    assert len(good)==1, good
    mp=good[0]; r=list(d['terminal'])
    for o,x,y,z in reversed(prog): ap(mp[o],r,x%16,y%16,z%16,True)
    a=bytes(r).hex()
    assert hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256']
    return a
