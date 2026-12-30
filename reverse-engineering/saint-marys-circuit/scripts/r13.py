from lib import *
O=sys.argv[1]
d=load(O,13,1)[0]['json'];p=d['p'];n=17
circ=lambda x:[[x[(i-j)%n] for j in range(n)] for i in range(n)]
ks=Counter()
for x,y in d['probes']:
    s=solvep(circ(x),[[v] for v in y],p)
    if s:ks[tuple(v[0] for v in s)]+=1
print(ks.most_common(2));k=ks.most_common(1)[0][0]
o=[]
for t in d['target']:o+=[v[0] for v in solvep(circ(k),[[v] for v in t],p)]
a1=bytes(o).rstrip(b'\0').decode('latin1');chk(a1,d)
d=load(O,13,3)[0]['json'];P=d['probes'];B=[]
for s in range(32):
    B.append(max((sum((x>>i&1)^(y>>s&1)==c for x,y in P),i,c) for i in range(32) for c in(0,1)))
print(sorted(b[0] for b in B)[:5]);assert len({b[1] for b in B})==32
a2=b''.join(sum(((t>>s&1)^c)<<i for s,(_,i,c) in enumerate(B)).to_bytes(4,'little') for t in d['target']).decode('latin1')
if not chk(a2,d):a2=a2.rstrip('\0');chk(a2,d)
save(O,13,a1,a2)
