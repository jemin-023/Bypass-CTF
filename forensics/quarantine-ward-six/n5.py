import json,zlib,itertools
C=json.load(open('note5.txt'))['evidence'][0]['json']; P=C['precedence']; opts=[]
for b,g in enumerate(C['groups']):
    assert g['slot_sum']==16*b+6   # smallest free total, so block b holds positions 4b..4b+3
    m=sorted(g['members']); o=[]
    for q in itertools.permutations(range(4*b,4*b+4)):
        pos=dict(zip(m,q))
        if sum((i+1)*x for i,x in enumerate(q))==g['weighted'] and all(pos[a]<pos[c] for a,c in P if a in pos and c in pos): o.append(pos)
    opts.append(o)
print([len(o) for o in opts]); n=0
for c in itertools.product(*opts):
    pos={k:v for d in c for k,v in d.items()}
    s=','.join(sorted(pos,key=pos.get))
    if all(pos[a]<pos[b] for a,b in P) and zlib.crc32(s.encode())==C['order_crc32']: n+=1; print(s); open('a5.txt','w').write(s)
print('solutions',n)
