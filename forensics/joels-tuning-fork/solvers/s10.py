import json,hashlib,struct
d=json.load(open('pages/page10.txt'));o=d['evidence'][0]['json'];P=o['probes']
mp=[]
for j in range(32):
    best=max(((sum(((x>>i)&1)^m==((y>>j)&1) for x,y in P),i,m) for i in range(32) for m in (0,1)))
    mp.append(best)
print([b[0] for b in mp]);print(sorted(b[1] for b in mp)==list(range(32)))
out=b''
for y in o['target']:
    x=0
    for j,(_,i,m) in enumerate(mp): x|=(((y>>j)&1)^m)<<i
    out+=struct.pack('<I',x)
m=out.rstrip(b'\0');print(m,hashlib.sha256(m).hexdigest()==o['answer_sha256']);open('a10.txt','wb').write(m)
