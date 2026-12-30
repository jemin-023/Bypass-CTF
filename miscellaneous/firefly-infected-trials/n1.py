from lib import *
d=D(1);G={'AND':(0,0,0,1),'OR':(0,1,1,1),'XOR':(0,1,1,0),'NAND':(1,1,1,0),'NOR':(1,0,0,0),'XNOR':(1,0,0,1)}
R=[]
for i,(a,b) in enumerate(d['wires']):
    c=sorted((sum(t[9+i]!=g[2*t[a]+t[b]] for t in d['trace']),k) for k,g in G.items())
    print(i,c[:3]);R.append(c[0][1])
ans(1,R)
