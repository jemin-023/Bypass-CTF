from lib import *
d=D(27);n=d['inputs'];f={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'NAND':lambda a,b:1-(a&b),'NOR':lambda a,b:1-(a|b),'XNOR':lambda a,b:1-(a^b)}
T=[]
for x,y in d['observations']:
    w=x[:]
    for (a,b),o in zip(d['edges'],d['ops']):w.append(f[o](w[a],w[b]))
    T.append(w[n:])
T=list(zip(*T));C=list(zip(*[y for _,y in d['observations']]))
R=[T.index(c) for c in C];print(R)
ans(27,R) or ans(27,[r+n for r in R])
