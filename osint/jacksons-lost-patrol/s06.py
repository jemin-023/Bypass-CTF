exec(open('lib.py').read())
J=load(6);D=J[0][0]['json'];print({k:v for k,v in D.items() if k!='items'},len(D['items']))
I=D['items'];cc=D['class_counts']
def combos(classes):
    out=[(0,0,())]
    for c in classes:
        g=[x for x in I if x['class']==c]
        out=[(m+sum(x['mass'] for x in s),f+sum(x['flux'] for x in s),ids+tuple(x['id'] for x in s)) for m,f,ids in out for s in itertools.combinations(g,cc[c])]
    return out
AA=combos([0,3]);B=combos([1,2,4]);print(len(AA),len(B))
h=collections.defaultdict(list)
for m,f,i in B:h[(m,f)].append(i)
sol=[sorted(i+j) for m,f,i in AA for j in h.get((D['total_mass']-m,D['total_flux']-f),[])]
assert len(sol)==1;a1=','.join(sol[0])
P=J[1][0]['json'];best=None
for c in itertools.combinations(range(1,22),10):
    L={0,*c}
    if any(sum(v in L for v in q['vertices'])!=q['left_count'] for q in P['quotas']):continue
    w=sum(e[2] for e in P['edges'] if (e[0] in L)!=(e[1] in L))
    cand=(w,[0,*c])
    if best is None or cand<best:best=cand
finish(6,[a1,f"{best[0]}|{','.join(map(str,best[1]))}"])
