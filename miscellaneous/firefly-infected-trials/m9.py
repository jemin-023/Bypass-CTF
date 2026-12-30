from lib2 import *
d=obs(9,0)[0]
F={'ADD':lambda a,b:a+b&255,'SUB':lambda a,b:a-b&255,'MUL':lambda a,b:a*b&255,'XOR':lambda a,b:a^b,'ROL':lambda a,b:(a<<b%8|a>>8-b%8)&255,'MIX':lambda a,b:3*a+5*b&255}
def ev(e,M):
    s=[]
    for t in e:
        if isinstance(t,int):s.append(t)
        else:b=s.pop();a=s.pop();s.append(F[M[t]](a,b))
    return s[0]
C1=[]
for p in itertools.permutations(F):
    M=dict(zip(d['operators'],p));e=sum(ev(c['expression'],M)!=c['result'] for c in d['calibration'])
    if e<=8:
        m=bytes(ev(x,M) for x in d['program']);print(e,m,zlib.crc32(m)==d['crc32'])
        C1.append(m.decode('latin1')+'|'+','.join(f'{k}:{M[k]}' for k in sorted(M)))
d=obs(9,1)[0];n=8;g=dict(d['givens']);cg={c:i for i,q in enumerate(d['cages']) for c in q['cells']};S=[]
def go(v,D):
    # v: assigned; D: domains
    if len(v)==64:S.append(''.join(str(v[i]) for i in range(64)));return
    best=None
    for c in range(64):
        if c in v:continue
        q=d['cages'][cg[c]];rest=q['sum']-sum(v.get(x,0) for x in q['cells']);k=sum(x not in v for x in q['cells'])-1
        o=[x for x in D[c] if (rest==x if k==0 else k<=rest-x<=8*k)]
        if best is None or len(o)<len(best[1]):best=(c,o)
        if not o:return
    c,o=best
    for x in o:
        E=[s-{x} if (i//8==c//8 or i%8==c%8) and i!=c else s for i,s in enumerate(D)]
        go({**v,c:x},E)
go({},[{g[i]} if i in g else set(range(1,9)) for i in range(64)]);print(len(S))
multi(9,C1,S)
