import zlib,collections,hashlib
d=open('/root/w/archive.bin','rb').read()
S=[d[i:i+512] for i in range(0,len(d),512)]
I=lambda b:int.from_bytes(b,'big')
C=collections.defaultdict(list);H=[];F=[]
for i,s in enumerate(S):
    m=s[:4]
    if m==b'CLK2' and zlib.crc32(s[:13])==I(s[13:17]): C[s[4]].append((I(s[5:9]),I(s[9:13])))
    if m==b'HIX2' and zlib.crc32(s[:82])==I(s[82:86]): H.append((I(s[4:6]),I(s[6:10]),s[10:18],s[18:50],s[50:82]))
    if m==b'PLF2' and zlib.crc32(s[:25])==I(s[25:29]): F.append((s[4],I(s[5:9]),s[9:25],i))
for k in C: print(k,sorted(C[k]))
H.sort()
print(len({h[0] for h in H}),[ (h[0],h[1],h[2].hex(),h[3].hex()[:8],h[4].hex()[:8]) for h in H[:12]],H[-1][0])
print(collections.Counter(f[0] for f in F)); print(sorted(F)[:6]); print(d[6:40].hex())
print('----')
anchor=d[6:38]
A=[f[2] for f in F if f[0]==0];B=[f[2] for f in F if f[0]==1]
by=collections.defaultdict(list)
for h in H: by[h[0]].append(h)
xor=lambda a,b:bytes(x^y for x,y in zip(a,b))
sols=[]
for q in by:
    q0=by[q]
    for prev in {h[3] for h in q0}:
        t={h[4] for h in q0 if h[3]==prev}
        for tk,idd in {(h[1],h[2]) for h in q0}:
          pre=hashlib.sha256(q.to_bytes(2,'big')+tk.to_bytes(4,'big')+idd+prev)
          for a in A:
            for b in B:
                for raw,o in((a+b,'AB'),):
                    p=xor(raw,prev);z=pre.copy();z.update(p)
                    if z.digest() in t: sols.append((q,prev,z.digest(),p,o))
print(len(sols))
for s in sorted(sols): print(s[0],s[1].hex()[:8],s[2].hex()[:8],s[3],s[2]==anchor)
print('=====')
cur=anchor;ch=[]
m={s[2]:s for s in sols}
while cur in m: ch.append(m[cur]);cur=m[cur][1]
z=b''.join(s[3][3:3+s[3][2]] for s in sorted((s for s in ch if s[3][:1]==b'D'),key=lambda s:s[3][1]))
disp=zlib.decompress(z);print(len(ch),disp)
P=collections.defaultdict(dict)
for s in S:
    if s[:4]==b'PLX4':
        q,p,n,zz=[I(s[4+2*k:6+2*k]) for k in range(4)]
        if zz<=496 and zlib.crc32(s[:12+zz])==I(s[12+zz:16+zz]): P[q][p]=s[12:12+zz]
import pickle;pickle.dump({q:b''.join(P[q][k] for k in sorted(P[q])) for q in P},open('/root/w/plx.pkl','wb'))
open('/root/w/dispatch.txt','wb').write(disp)
