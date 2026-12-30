from lib import *
d=D(3);G={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'XNOR':lambda a,b:1-(a^b)}
fx=dict(d['fixed']);res=[]
for g in itertools.product(G,repeat=7):
    if any(g[i]!=o for i,o in fx.items()):continue
    m=0
    for x,y in d['probes']:
        w=list(x)
        for (a,b),o in zip(d['edges'],g):w.append(G[o](w[a],w[b]))
        m+=sum(w[t]!=v for t,v in zip(d['taps'],y))
    res.append((m,g))
res.sort();print(res[:6])
for m,g in res:
    if m==res[0][0] and ans(3,list(g)):break
