import sys;sys.path.insert(0,'/root')
from lib import *
import glob,zlib,struct
o=load(28,0,'spectrum-graph.json');C=o['costs'];n=len(C);ad=[[] for _ in C]
for a,b in o['edges']: ad[a].append(b);ad[b].append(a)
best=[10**9,None]
def go(i,col,c,dom):
    if c+sum(min(C[j][k] for k in range(4) if dom[j]>>k&1) for j in range(i,n))>=best[0]: return
    if i==n: best[:]=[c,col];return
    for k in range(4):
        if dom[i]>>k&1:
            d=dom[:];ok=True
            for j in ad[i]:
                if j>i: d[j]&=~(1<<k);ok&=d[j]>0
            if ok: go(i+1,col+str(k),c+C[i][k],d)
go(0,'',0,[15]*n);r=f'{best[0]}|{best[1]}';print(r)
c=load(28,1,'directory-card.json');V=set()
for f in glob.glob(B+'pages/28/rec1_fragments_*'):
    d=open(f,'rb').read()
    for rev in 'AB':
        if rev=='A': pt,od,l,cr=struct.unpack('<BBHI',d[:8])
        else: cr,od,pt,l=struct.unpack('>IBBH',d[:8])
        b=d[8:]
        if l!=len(b) or l%2: continue
        b=bytes(x^((pt^(od*29))&255) for x in b);out=bytearray();ok=True
        for i in range(0,l,2):
            ct,v=(b[i],b[i+1]) if rev=='A' else (b[i+1],b[i])
            if not ct: ok=False;break
            out+=bytes([v])*ct
        if not ok: continue
        p=0;q=bytearray()
        for x in out: p^=x;q.append(p)
        if zlib.crc32(q)==cr: V.add((od,pt,cr,bytes(q)))
print(len(V));sols=[];N=c['blocks']
def walk(i,tag,acc):
    if i==N:
        a=b''.join(x[3] for x in acc)
        if acc[-1][2]==c['terminal_crc32'] and hashlib.sha256(a).hexdigest()==c['archive_sha256']: sols.append(a.decode())
        return
    for x in V:
        if x[0]==i%8 and x[1]==tag: walk(i+1,x[2]&255,acc+[x])
walk(0,0,[]);print(len(sols),sols[0][:200]);trysave(28,[r,sols])
