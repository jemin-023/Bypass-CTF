import sys;sys.path.insert(0,'/root');sys.setrecursionlimit(9999)
from lib import *
import glob,zlib,struct
o=load(26,0,'alignment.json');a,b,S,D,I=o['first'],o['second'],o['substitution'],o['deletion'],o['insertion'];n,m=len(a),len(b)
F=[[None]*(m+1) for _ in range(n+1)]
for i in range(n,-1,-1):
    for j in range(m,-1,-1):
        c=[]
        if i<n: v=F[i+1][j];c.append((v[0]+D[a[i]],'D'+v[1]))
        if j<m: v=F[i][j+1];c.append((v[0]+I[b[j]],'I'+v[1]))
        if i<n and j<m: v=F[i+1][j+1];c.append((v[0]+S[a[i]][b[j]],'M'+v[1]))
        F[i][j]=min(c) if c else (0,'')
r=f'{F[0][0][0]}|{F[0][0][1]}';print(r)
c=load(26,1,'card.json');G={}
for f in glob.glob(B+'pages/26/rec1_blocks_*'):
    d=open(f,'rb').read();s,pc,l,cr=struct.unpack('>HIHI',d[:12]);b=d[12:]
    k=(pc^s*41)&255;p=0;q=bytearray()
    for x in b: p=x^p^k;q.append(p)
    ok=len(b)==l and zlib.crc32(q)==cr;print(s,pc,l,cr,ok)
    if ok: G[s,pc]=(bytes(q),cr)
out=b'';pc=0;s=0
while (s,pc) in G: q,pc=G[s,pc];out+=q;s+=1
print(pc==c['terminal_crc'],hashlib.sha256(out[:c['size']]).hexdigest()==c['archive_sha256']);trysave(26,[r,out[256:304].decode()])
