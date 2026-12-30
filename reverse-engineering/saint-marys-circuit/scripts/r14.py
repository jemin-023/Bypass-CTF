from lib import *
import heapq
O=sys.argv[1]
d=load(O,14,1)[0]['json'];G=d['rows']
for r in range(len(G)):
    for c in range(len(G[r])):
        if G[r][c]=='S':st=(r,c,0,0,0,0)
mv=[('D',1,0),('L',0,-1),('R',0,1),('U',-1,0)]
def nxt(s):
    r,c,K,D,B,t=s
    for m,dr,dc in mv:
        a,b=r+dr,c+dc
        if not(0<=a<len(G) and 0<=b<len(G[a])):continue
        g=G[a][b]
        if g=='#':continue
        w=3 if g=='~' else 1;k,q,z=K,D,B
        if g in 'abc':k|=1<<'abc'.index(g)
        elif g in 'ABC':
            i=1<<'ABC'.index(g)
            if not q&i:
                if not k&i:continue
                q|=i
        elif g in '1234':z^=1<<int(g)-1
        elif g=='!' and z!=15:continue
        elif g=='%' and z&5!=5:continue
        elif g=='?' and (t+w)%5 not in(0,1):continue
        elif g=='X':
            if (k,q,z)!=(7,7,15):continue
            yield m,w,'GOAL';continue
        yield m,w,(a,b,k,q,z,(t+w)%5)
    yield 'W',1,(r,c,K,D,B,(t+1)%5)
rev=defaultdict(list);seen={st};Q=[st]
while Q:
    s=Q.pop()
    for m,w,n in nxt(s):
        rev[n].append((s,w))
        if n!='GOAL' and n not in seen:seen.add(n);Q.append(n)
print(len(seen));dist={'GOAL':0};H=[(0,0,'GOAL')];ct=0
while H:
    e,_,s=heapq.heappop(H)
    if e>dist[s]:continue
    for p,w in rev[s]:
        if e+w<dist.get(p,1e9):dist[p]=e+w;ct+=1;heapq.heappush(H,(e+w,ct,p))
s=st;path=''
while s!='GOAL':
    m,w,s=min(((m,w,n) for m,w,n in nxt(s) if n in dist and dist[n]+w==dist[s]),key=lambda q:q[0])
    path+=m
a1=f'{dist[st]}|{path}';print(a1,d['time_limit'])
d=load(O,14,3)[0]['json'];N=169;kn=d['known'];kn=kn.items() if isinstance(kn,dict) else kn
R=[(1<<int(k),v) for k,v in kn]+[(sum(1<<c for c in q['cells']),q['parity']) for q in d['parities']]
s=solve(R,N);a2=''.join(str(s>>i&1) for i in range(N));print(a2,zlib.crc32(a2.encode())==d['checksum'])
save(O,14,a1,a2)
