from lib import *
d=D(5);G={'AND':(0,0,0,1),'OR':(0,1,1,1),'XOR':(0,1,1,0),'NAND':(1,1,1,0),'NOR':(1,0,0,0),'XNOR':(1,0,0,1)}
F=[]
for i,((a,b),o) in enumerate(zip(d['edges'],d['nominal'])):
    ok=[k for k,g in G.items() if all(y[i]==g[2*(x+y)[a]+(x+y)[b]] for x,y in d['observations'])]
    if o not in ok:F.append([[i,k] for k in ok]);print(i,o,ok)
for c in itertools.product(*F):
    if ans(5,list(c)):break
