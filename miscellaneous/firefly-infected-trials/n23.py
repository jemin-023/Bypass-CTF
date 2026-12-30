from lib import *
d=D(23);f={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'NAND':lambda a,b:1-(a&b),'NOR':lambda a,b:1-(a|b),'XNOR':lambda a,b:1-(a^b)}
def ev(k):
    w=[]
    for i in range(3+len(d['edges'])):
        if i<3:v=d['inputs'][i]
        else:
            a,b=d['edges'][i-3];v=f[d['operations'][i-3]](w[a],w[b])
        w.append(v^(i==k))
    return w
N=ev(-1)
ans(23,[sum((x!=y)<<i for i,(x,y) in enumerate(zip(N,ev(k)))) for k in range(len(N))])
