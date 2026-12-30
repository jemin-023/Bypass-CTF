import sys;sys.path.insert(0,'/root')
from lib import *
from collections import Counter
from itertools import combinations
import glob,zlib,struct
c=load(31,0,'control-points.json');s=load(31,0,'surveys.json');print({k:v for k,v in s.items() if k!='stations'},len(s['stations']));TR={};bad=[]
for f in 'ABC':
    T=[t for t in c['ties'] if t['frame']==f];b=(0,)
    for sw in(0,1):
        for a in(1,-1):
            for d in(1,-1):
                for k in c['scales']:
                    g=lambda p:(k*a*p[sw],k*d*p[1-sw])
                    o,n=Counter((t['global'][0]-g(t['local'])[0],t['global'][1]-g(t['local'])[1]) for t in T).most_common(1)[0]
                    b=max(b,(n,sw,a,d,k,o))
    print(f,b,len(T));_,sw,a,d,k,o=b;TR[f]=lambda p,sw=sw,a=a,d=d,k=k,o=o:(k*a*p[sw]+o[0],k*d*p[1-sw]+o[1])
    bad+=[t['id'] for t in T if list(TR[f](t['local']))!=t['global']]
S=[(t['id'],TR[t['frame']](t['local']),t['square_range']) for t in s['stations']];C=Counter()
for (i,p,r),(j,q,u),(l,w,v) in combinations(S,3):
    a1,b1=2*(q[0]-p[0]),2*(q[1]-p[1]);a2,b2=2*(w[0]-p[0]),2*(w[1]-p[1]);D=a1*b2-a2*b1
    if not D: continue
    n0=p[0]**2+p[1]**2;c1=r-u+q[0]**2+q[1]**2-n0;c2=r-v+w[0]**2+w[1]**2-n0
    X=c1*b2-c2*b1;Y=a1*c2-a2*c1
    if X%D==0 and Y%D==0: C[X//D,Y//D]+=1
A=[]
for b,n in C.most_common(5):
    rb=sorted(i for i,p,r in S if (p[0]-b[0])**2+(p[1]-b[1])**2!=r);print(b,n,len(S)-len(rb))
    if len(S)-len(rb)==19 and max(map(abs,b))<=2048: A.append(f"{b[0]},{b[1]}|{','.join(sorted(bad))}|{','.join(rb)}")
print(A)
c=load(31,1,'archive-card.json');k=load(31,1,'codec-calibration.json');w={x['index']:Counter(x['observations']).most_common(1)[0][0] for x in k['witnesses']};tab=[w[i] for i in range(len(w))];print(len(set(tab)),{a:b for a,b in k.items() if a not in('witnesses','possible_characters')})
G={};RG={}
from itertools import product
for f in glob.glob(B+'pages/31/rec1_weaves_*'):
    d=open(f,'rb').read();RG.setdefault((d[:7],len(d)),[]).append(d[7:])
print(len(RG),Counter(len(v) for v in RG.values()))
for (hd,_),V in RG.items():
    cr,sz,pt=struct.unpack('>IHB',hd);op=[sorted(set(x)) for x in zip(*V)]
    op=[[v for v in o if (v>0 if i%2==0 else v<95)] for i,o in enumerate(op)]
    m=1
    for o_ in op: m*=len(o_)
    hit=0
    if 0<m<5000:
      for b in product(*op):
        if sum(b[::2])!=sz: continue
        t=tab[:];L=[]
        for i in range(0,len(b),2):
            for _ in range(b[i]): x=t.pop(b[i+1]);t.insert(0,x);L.append(x)
        n=len(L);nx=sorted(range(n),key=lambda i:(L[i],i))
        for p in range(n):
            o=[];j=nx[p]
            for _ in range(n): o.append(L[j]);j=nx[j]
            if zlib.crc32(bytes(o))==cr: G.setdefault((bytes(o)[:2],pt),{})[cr]=bytes(o);hit=1
    print(hd.hex(),len(V),m,hit)
print(len(G));sols=[]
def go(i,pt,acc,cr):
    if i==c['parts']:
        for h in(b''.join(acc),b''.join(a[3:] for a in acc)):
            if hashlib.sha256(h).hexdigest()==c['archive_sha256'] and cr==c['terminal_crc32']: sols.append(b''.join(a[3:] for a in acc).decode())
        return
    for C_,o in G.get((b'%02d'%i,pt),{}).items(): go(i+1,C_&255,acc+[o],C_)
go(0,0,[],0);print(sols);trysave(31,[A,sols])
