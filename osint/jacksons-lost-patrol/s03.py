exec(open('lib.py').read())
J=load(3);P=J[0][0]['json'];L=P['left_preferences'];R=P['right_preferences'];C=P['costs']
rl=[{x:i for i,x in enumerate(r)} for r in R];ll=[{x:i for i,x in enumerate(r)} for r in L]
best=None
for p in itertools.permutations(range(9)):
    inv=[0]*9
    for i,j in enumerate(p):inv[j]=i
    if any(rl[j][i]<rl[j][inv[j]] for i in range(9) for j in L[i][:ll[i][p[i]]]):continue
    c=sum(C[i][p[i]] for i in range(9))
    if best is None or (c,p)<best:best=(c,p)
a1=f"{best[0]}|{','.join(map(str,best[1]))}"
E=J[1][0]['json'];print(E.keys(),E['leaves'][:3])
M=collections.defaultdict(list)
for a,b,h in E['replicates']:M[frozenset((a,b))].append(h)
print(collections.Counter(len(v) for v in M.values()))
D={k:sorted(v)[len(v)//2] for k,v in M.items()}
for k,v in M.items():
    c=collections.Counter(v).most_common(1)[0]
    assert c[0]==D[k] and c[1]>=5,(k,v)
cl=[frozenset([x]) for x in E['leaves']];out=[]
while len(cl)>1:
    d,i,j=min((D[frozenset((a,b))],i,j) for i,j in itertools.combinations(range(len(cl)),2) for a in [min(cl[i])] for b in [min(cl[j])])
    h={D[frozenset((a,b))] for a in cl[i] for b in cl[j]};assert len(h)==1,h
    u=cl[i]|cl[j];out.append(f"{d}:{','.join(sorted(u))}")
    cl=[c for k,c in enumerate(cl) if k not in(i,j)]+[u]
assert len({o.split(':')[0] for o in out})==len(out)
print(a1)
finish(3,[a1,';'.join(out)])
