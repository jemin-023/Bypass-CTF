import json,hashlib,random
D=json.load(open('note12.txt'))['evidence'][0]['json']; C=D['constraints']; S=sorted({x for c in C for x in c[:2]}); random.seed(2)
best=(-1,)
for t in range(20000):
    e=C[:]; random.shuffle(e); pos={S[0]:0}; ch=True
    while ch and len(pos)<len(S):
        ch=False
        for a,b,v in e:
            if a in pos and b not in pos: pos[b]=pos[a]+v; ch=True
            elif b in pos and a not in pos: pos[a]=pos[b]-v; ch=True
    n=sum(pos[b]-pos[a]==v for a,b,v in C)
    if n>best[0]: best=(n,pos)
    if n==len(C)-6: break
n,pos=best; print('ok',n,'of',len(C),'stations',len(S),'distinct',len(set(pos.values())))
for o in (sorted(S,key=pos.get),sorted(S,key=pos.get,reverse=True)):
    A=','.join(o); h=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']; print(h,A)
    if h: open('a12.txt','w').write(A)
