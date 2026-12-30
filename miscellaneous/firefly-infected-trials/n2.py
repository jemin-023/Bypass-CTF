from lib import *
d=D(2);O=d['observations']
f={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'NAND':lambda a,b:1-(a&b),'NOR':lambda a,b:1-(a|b),'XNOR':lambda a,b:1-(a^b)}
R=[]
for i,o in enumerate(d['operations']):
    c=sorted((sum(y[i]!=f[o](x[a],x[b]) for x,y in O),(a,b)) for a,b in itertools.combinations(range(d['inputs']),2))
    print(c[:2]);R.append(list(c[0][1]))
ans(2,R)
