import json,hashlib,base64,zlib,itertools
from collections import Counter,defaultdict
ev=json.load(open('note3.txt'))['evidence']
E={e['name']:e.get('json') for e in ev}; card=E['archive-card.json']
T=[None]*95
for w in E['codec-calibration.json']['witnesses']: T[w['index']]=Counter(w['observations']).most_common(1)[0][0]
assert sorted(T)==list(range(32,127))
def unb(L):
    n=len(L); order=sorted(range(n),key=lambda i:(L[i],i)); F=[L[i] for i in order]
    for r in range(n):
        o=[];j=r
        for _ in range(n): o.append(F[j]); j=order[j]
        yield bytes(o)
C=defaultdict(set)
G=defaultdict(set)
for e in ev:
    if 'base64' in e:
        d=base64.b64decode(e['base64']); G[d[:4],len(d)].add(d)
cands=[]
for k,g in G.items():
    pos=[sorted({d[i] for d in g}) for i in range(k[1])]
    n=1
    for p in pos: n*=len(p)
    print(k[0].hex(),k[1],'variants',len(g),'combos',n,[(i,[hex(x) for x in p]) for i,p in enumerate(pos) if len(p)>1])
    cands+= list(g) if n>20000 else [bytes(c) for c in itertools.product(*pos)]
for d in cands:
    crc=int.from_bytes(d[:4],'big'); size=int.from_bytes(d[4:6],'big'); par=d[6]; r=d[7:]
    t=T[:]; L=[]; ok=len(r)%2==0
    for c,i in zip(r[::2],r[1::2]):
        if c==0 or i>94 or len(L)>size: ok=False;break
        for _ in range(c): x=t.pop(i); t.insert(0,x); L.append(x)
    if not ok or len(L)!=size: continue
    for p in unb(L):
        if zlib.crc32(p)==crc and p[2:3]==b'|' and p[:2].isdigit(): C[int(p[:2])].add((crc,par,p))
for k in sorted(C): print(k,C[k])
sols=[]
def go(i,ch):
    if i==card['parts']:
        if ch[-1][0]==card['terminal_crc32']: sols.append(ch)
        return
    for c in C[i]:
        if i==0 or c[1]==ch[-1][0]&255: go(i+1,ch+[c])
go(0,[])
print(len(sols))
for s in sols:
    m=b''.join(c[2][3:] for c in s); f=b''.join(c[2] for c in s)
    print([hashlib.sha256(x).hexdigest()==card['archive_sha256'] for x in(m,f)],m)
    if card['archive_sha256'] in (hashlib.sha256(m).hexdigest(),hashlib.sha256(f).hexdigest()): open('a3.txt','wb').write(m)
