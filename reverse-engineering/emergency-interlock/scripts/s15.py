import json,itertools,hashlib
from collections import Counter
g=json.load(open('note15.json'))['evidence'][0]['json']
F=g['assembly'];order=[];mask=[]
for s in range(4):
    c,f,m=max((Counter(l[f]^p[s] for l,p in F).most_common(1)[0][::-1][0],f,Counter(l[f]^p[s] for l,p in F).most_common(1)[0][0]) for f in range(4))
    order.append(f);mask.append(m);print(s,f,m,c)
def un(q):
    r=[0]*4
    for s in range(4):r[order[s]]=q[s]^mask[s]
    return r
T=[(b,[un(i) for i in I],a) for b,I,a in g['traces']];P=[un(i) for i in g['program']]
ops=sorted({i[0] for t in T for i in t[1]}|{i[0] for i in P});print(ops)
rol=lambda x,k:((x<<k)|(x>>(8-k)))&255
def ex(r,ins,m,inv=False):
    r=list(r)
    for o,a,b,c in(reversed(ins) if inv else ins):
        n=m[o]
        if n=='X':r[a]^=r[b]^r[c]
        elif n=='A':r[a]=(r[a]+(r[c]-r[b] if inv else r[b]-r[c]))&255
        elif n=='R':r[a]=rol(r[a],(-r[b] if inv else r[b])&7)
        else:r[a],r[b]=r[b],r[a]
    return r
for p in itertools.permutations('XARS'):
    m=dict(zip(ops,p));k=sum(ex(b,I,m)==a for b,I,a in T)
    if k>len(T)*.5:
        print(m,k,len(T));i=ex(g['terminal'],P,m,True);h=bytes(i).hex()
        print(ex(i,P,m)==g['terminal'],hashlib.sha256(h.encode()).hexdigest()==g['answer_sha256']);open('a15.txt','w').write(h)
