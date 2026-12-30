from lib import *
d=D(16);n=d['input_count'];f={'AND':lambda a,b:a&b,'OR':lambda a,b:a|b,'XOR':lambda a,b:a^b,'NAND':lambda a,b:1-(a&b),'NOR':lambda a,b:1-(a|b),'XNOR':lambda a,b:1-(a^b)}
E=d['edges'];O=d['operations']
w=[0]*n
for (a,b),o in zip(E,O):w.append(f[o](w[a],w[b]))
Q=defaultdict(list)
for t,i,v in d['input_events']:Q[t].append((i,v))
R=[]
while Q:
    t=min(Q);ch=set()
    for i,v in Q.pop(t):
        if w[i]!=v:
            w[i]=v;ch.add(i)
            if i==n+len(E)-1:R.append([t,i,v])
    for g,(a,b) in enumerate(E):
        if a in ch or b in ch:Q[t+d['delays'][g]].append((n+g,f[O[g]](w[a],w[b])))
ans(16,R)
