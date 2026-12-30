import json,hashlib
D=json.load(open('note13.txt'))['evidence'][0]['json']
for sg in(1,-1):
    G={};bad=0
    for s,r,c in D['records']:
        for j in range(16):
            v=c[(j-sg*r)%16]; bad+=G.setdefault((s+j)%101,v)!=v
    A=','.join(str(G.get(i)) for i in D['indices']); h=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']
    print(sg,'conflicts',bad,'cells',len(G),h,A)
    if h: open('a13.txt','w').write(A)
