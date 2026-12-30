from lib2 import *
d=obs(10,0)[0];src=[];mask=[]
for i in range(4):
    C=Counter((f,l[f]^p[i]) for l,p in d['assembly'] for f in range(4));print(C.most_common(2));(f,k),_=C.most_common(1)[0];src.append(f);mask.append(k)
def un(q):
    l=[0]*4
    for j in range(4):l[src[j]]=q[j]^mask[j]
    return l
T=[(s,[un(i) for i in I],e) for s,I,e in d['traces']];P=[un(i) for i in d['program']]
def ex(o,r,a,b,c,inv=0):
    if o==0:r[a]^=r[b]^r[c]
    elif o==1:r[a]=r[a]+(r[c]-r[b] if inv else r[b]-r[c])&255
    elif o==2:
        s=r[b]&7;s=(8-s)%8 if inv else s;r[a]=(r[a]<<s|r[a]>>8-s)&255
    else:r[a],r[b]=r[b],r[a]
ops=sorted({i[0] for i in P});print(ops);C1=[]
for p in itertools.permutations(range(4)):
    M=dict(zip(ops,p))
    for s,I,e in T:
        r=s[:]
        for x,a,b,c in I:ex(M[x],r,a,b,c)
        if r!=e:break
    else:
        r=d['terminal'][:]
        for x,a,b,c in reversed(P):ex(M[x],r,a,b,c,1)
        h=bytes(r).hex();print(h,hashlib.sha256(h.encode()).hexdigest()==d['answer_sha256']);C1.append(h)
o=obs(10,1);cap,cal=(o if 'bits' in o[0] else o[::-1])
def enc(n):
    a,b,c,e=[n>>k&1 for k in(3,2,1,0)];return [a^b^e,a^c^e,a,b^c^e,b,c,e]
W=[enc(n) for n in range(16)];pm=[];pol=[]
for j in range(7):
    s=sorted(((sum(W[n][k]^v!=w[j] for n,w in cal['training']),k,v) for k in range(7) for v in(0,1)));print(s[:2]);pm.append(s[0][1]);pol.append(s[0][2])
N=cap['word_count'];tag={t['tag']:t['actual_plane'] for t in cal['plane_tags']};pl={tag[t]:cap['bits'][i*N:(i+1)*N] for i,t in enumerate(cap['planes'])}
nib=[]
for w in range(N):
    c=[0]*7
    for j in range(7):c[pm[j]]=int(pl[j][w])^pol[j]
    nib.append(min(range(16),key=lambda n:sum(x!=y for x,y in zip(W[n],c))))
C2=[]
for hi in(0,1):
    b=bytes((nib[i]<<4|nib[i+1]) if not hi else nib[i+1]<<4|nib[i] for i in range(0,N,2));ok=zlib.crc32(b[:-4])==int.from_bytes(b[-4:],'big');print(b,ok)
    if ok:C2.append(b[:-4].decode()+'|'+','.join(map(str,pm))+'|'+''.join(map(str,pol)))
multi(10,C1,C2)
