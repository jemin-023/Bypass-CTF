import sys,json
from collections import Counter,defaultdict
d=json.load(open(sys.argv[1])); L=d['leaves']
M=defaultdict(list)
for a,b,v in d['replicates']: M[tuple(sorted((a,b)))].append(v)
D={}
for k,v in M.items():
    c=Counter(v).most_common(); assert len(v)==7 and c[0][1]>=4,(k,v); D[k]=c[0][0]
assert len(D)==len(L)*(len(L)-1)//2
cl={l:frozenset([l]) for l in L}; merges=[]
for h in sorted(set(D.values())):
    pairs=[k for k,v in D.items() if v==h]
    groups=set()
    for a,b in pairs: groups.add(cl[a]); groups.add(cl[b])
    assert len(groups)==2,(h,len(groups))
    new=frozenset().union(*groups)
    for a in new: cl[a]=new
    # check all cross pairs have height h
    g1,g2=groups; assert all(D[tuple(sorted((a,b)))]==h for a in g1 for b in g2)
    merges.append('%d:%s'%(h,','.join(sorted(new))))
assert len(merges)==len(L)-1
ans=';'.join(merges); print(ans[:300]); open('/root/w/a17.txt','w').write(ans)
