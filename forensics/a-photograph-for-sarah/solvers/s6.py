import sys,json,itertools,random,numpy as np
from collections import Counter
D=sys.argv[1]; rc=json.load(open(D+'/relative-control.json')); br=json.load(open(D+'/beacon-ranges.json'))
perms=[]
for p in itertools.permutations(range(3)):
    for sg in itertools.product([1,-1],repeat=3):
        M=np.zeros((3,3),int)
        for i in range(3): M[i,p[i]]=sg[i]
        perms.append(M)
T={'F0':(np.eye(3,dtype=int),0)}
G=lambda f,x:T[f][0]@np.array(x)+T[f][1]
ties=rc['ties']
known={'F0'}
while len(known)<5:
    for a,b in [('F0','F1'),('F0','F3'),('F1','F2'),('F1','F4'),('F2','F3'),('F3','F4')]:
        for k,u in ((a,b),(b,a)):
            if k in known and u not in known:
                pt=[t for t in ties if {t['a'],t['b']}=={a,b}]
                best=None
                for M in perms:
                    for s in rc['scales']:
                        vals=[]
                        for t in pt:
                            kl=t['a_local'] if t['a']==k else t['b_local']; ul=t['b_local'] if t['a']==k else t['a_local']
                            vals.append(tuple(G(k,kl)-s*M@np.array(ul)))
                        v,c=Counter(vals).most_common(1)[0]
                        if best is None or c>best[0]: best=(c,s*M,np.array(v))
                print(k,'->',u,best[0]); T[u]=(best[1],best[2]); known.add(u)
bad=[]
for t in ties:
    if not (G(t['a'],t['a_local'])==G(t['b'],t['b_local'])).all(): bad.append(t['id'])
print('bad ties',len(bad),sorted(bad))
st=br['stations']; P=np.array([G(s['frame'],s['local']) for s in st]); R=np.array([s['squared_range'] for s in st])
lo,hi=br['bounds']; cands=Counter(); rng=random.Random(0)
for _ in range(20000):
    S=rng.sample(range(len(st)),4)
    A=np.array([2*(P[S[j]]-P[S[0]]) for j in range(1,4)],float)
    y=np.array([R[S[0]]-R[S[j]]-P[S[0]]@P[S[0]]+P[S[j]]@P[S[j]] for j in range(1,4)],float)
    try: B=np.linalg.solve(A,y)
    except: continue
    if np.allclose(B,np.round(B),atol=1e-6):
        B=np.round(B).astype(int)
        if (B>=lo).all() and (B<=hi).all():
            cnt=int((((P-B)**2).sum(1)==R).sum()); cands[tuple(B)]=cnt
print(cands.most_common(4))
Bt=[b for b,c in cands.items() if c==br['genuine_ranges']]
print(Bt)
B=np.array(Bt[0]); badr=sorted(s['id'] for s,p,r in zip(st,P,R) if ((p-B)**2).sum()!=r)
# corrupted = stations matching neither beacon
other=[b for b,c in cands.items() if c==15]
print('false beacon',other)
Bf=np.array(other[0]) if other else None
corr=sorted(s['id'] for s,p,r in zip(st,P,R) if ((p-B)**2).sum()!=r and (Bf is None or ((p-Bf)**2).sum()!=r))
ans='%d,%d,%d|'%tuple(B)+','.join(sorted(bad))+'|'+','.join(corr); print(ans); open('/root/w/a6.txt','w').write(ans)
for f in T: print(f,np.array(T[f][0]).tolist(),np.array(T[f][1]).tolist())
for t in ties:
    d=G(t['a'],t['a_local'])-G(t['b'],t['b_local'])
    if d.any(): print(t['id'],d.tolist())
for s,p,r in zip(st,P,R):
    print(s['id'],s['frame'],((p-B)**2).sum()-r, ((p-Bf)**2).sum()-r)
