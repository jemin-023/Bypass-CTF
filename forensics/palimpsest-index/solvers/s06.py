import sys;sys.path.insert(0,'/root')
from lib import *
import zlib,itertools,struct
print(json.dumps(load(6,0,'plate-card.json'))[:1500]);o=load(6,0,'plate-card.json')
def bmp(f):
    d=open(f,'rb').read();off=I(d,10);w,h=struct.unpack('<ii',d[18:26]);H=abs(h);st=(w*3+3)//4*4
    rows=[[tuple(d[off+y*st+3*x:off+y*st+3*x+3]) for x in range(w)] for y in range(H)]
    return rows if h<0 else rows[::-1]
I=lambda d,p:struct.unpack('<I',d[p:p+4])[0]
cols=[tuple(c) for c in o['fiducial_bgr']]
print(cols)
fr=set()
for n in range(4):
    a=bmp(B+f'pages/06/rec0_plate-{n}-exposed.bmp');r=bmp(B+f'pages/06/rec0_plate-{n}-reference.bmp');H=len(r);W=len(r[0])
    P=[[(x,y) for y in range(H) for x in range(W) if r[y][x]==c] for c in cols];print([len(p) for p in P])
    for p0 in P[0]:
        for p1 in P[1]:
            e=(p1[0]-p0[0],p1[1]-p0[1])
            for f in((-e[1],e[0]),(e[1],-e[0])):
                if (p0[0]+f[0],p0[1]+f[1]) not in P[2]: continue
                for c in range(3):
                    b=''
                    try:
                        for y in range(1,16):
                            for x in range(1,16):
                                X=p0[0]+x*e[0]+y*f[0];Y=p0[1]+x*e[1]+y*f[1]
                                if X<0 or Y<0: raise IndexError
                                k=(x+2*y+c)%3;b+=str((a[Y][X][k]^r[Y][X][k])&1)
                    except IndexError: continue
                    m=int(b[:208],2).to_bytes(26,'big')
                    if zlib.crc32(m[:22])==int.from_bytes(m[22:],'big'): print(n,m);fr.add(m[:22])
crc=[v for k,v in o.items() if 'crc' in k.lower()][0]
if isinstance(crc,str): crc=int(crc,16)
A=None
for t in itertools.permutations(sorted(fr),3):
    if [x[0] for x in t]!=[0,1,2]: continue
    s=b''.join(x[2:] for x in t)
    if zlib.crc32(s)==crc: A=s.decode();print('OK',A)
o=load(6,1,'telegraph.json');print({k:v for k,v in o.items() if k not in('partial_lengths','transmitted_bits')},len(o['transmitted_bits']))
bits=[int(c) for c in o['transmitted_bits']];N=len(bits);L=o['lanes']
pos=[i for l in range(L) for i in range(l,N,L)]  # transmitted idx -> raw idx
wk=[k for k in o if 'window' in k][0];ws=o[wk];n=o.get('plaintext_length',o.get('length'));crc=[v for k,v in o.items() if 'crc' in k][0]
un=sorted(k for k,v in o['partial_lengths'].items() if v is None)
raw0=[0]*N
for i,p in enumerate(pos): raw0[p]=bits[i]
bur=[[(s,l) for l in(2,3,4) for s in range(a,b-l+1)] for a,b in ws]
res=[]
for pm in sorted(set(itertools.permutations(o['erased_length_multiset']))):
    ln=dict(o['partial_lengths']);ln.update(zip(un,pm))
    code=0;pl=0;D={}
    for l,ch in sorted((l,c) for c,l in ln.items()):
        code<<=l-pl;pl=l;D[(1<<l)|code]=ch;code+=1
    for s1,l1 in bur[0]:
        r1=raw0[:]
        for i in range(s1,s1+l1): r1[pos[i]]^=1
        for s2,l2 in bur[1]:
            r=r1[:]
            for i in range(s2,s2+l2): r[pos[i]]^=1
            c=1;out=[]
            for b in r:
                c=c<<1|b
                if c in D: out.append(D[c]);c=1
                elif c>1024: break
            if c==1 and len(out)==n:
                s=''.join(out)
                if zlib.crc32(s.encode())==crc:
                    res.append(f"{s}|{s1}:{l1},{s2}:{l2}|"+','.join(f'{a}:{b}' for a,b in zip(un,pm)));print(res[-1])
if A and len(res)==1: save(6,[A,res[0]])
