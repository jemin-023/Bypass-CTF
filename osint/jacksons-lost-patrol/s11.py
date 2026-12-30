exec(open('lib.py').read())
import numpy as np
J=load(11);B=J[0][0]['json'];T=J[0][1]['json'];Cl=J[1][0]['json']
perms=[]
for p in itertools.permutations(range(3)):
    for sg in itertools.product((1,-1),repeat=3):
        M=np.zeros((3,3),int)
        for g in range(3):M[g,p[g]]=sg[g]
        perms.append((p,sg,M))
tf={'F0':(np.eye(3,dtype=int),np.zeros(3,int))}
pairs=collections.defaultdict(list)
for t in T['ties']:pairs[(t['a'],t['b'])].append(t)
while len(tf)<len(T['frames']):
    prog=False
    for (a,b),L in pairs.items():
        for known,new,kk,nk in ((a,b,'a_local','b_local'),(b,a,'b_local','a_local')):
            if known in tf and new not in tf:
                Mk,tk=tf[known];G=[Mk@np.array(t[kk])+tk for t in L]
                found={}
                for s in T['scales']:
                    for _,_,M in perms:
                        c=collections.Counter(tuple(g-s*M@np.array(t[nk])) for g,t in zip(G,L))
                        tr,n=c.most_common(1)[0]
                        if n>=10:found[(s,tuple(M.flat),tr)]=(s*M,np.array(tr))
                if len(found)==1:tf[new]=next(iter(found.values()));prog=True
                else:print('pair',a,b,len(found))
    assert prog
bad=[]
for t in T['ties']:
    ga=tf[t['a']][0]@np.array(t['a_local'])+tf[t['a']][1];gb=tf[t['b']][0]@np.array(t['b_local'])+tf[t['b']][1]
    if (ga!=gb).any():bad.append(t['id'])
print('bad ties',len(bad))
S=B['stations'];G=np.array([tf[s['frame']][0]@np.array(s['local'])+tf[s['frame']][1] for s in S]);R=np.array([s['squared_range'] for s in S])
lo,hi=B['bounds']
import random;random.seed(0);sols={}
for it in range(20000):
    i=random.sample(range(len(S)),4)
    A=2*(G[i[1:]]-G[i[0]]);v=R[i[0]]-R[i[1:]]+(G[i[1:]]**2).sum(1)-(G[i[0]]**2).sum()
    try:x=np.linalg.solve(A.astype(float),v.astype(float))
    except np.linalg.LinAlgError:continue
    if not np.isfinite(x).all() or np.abs(x).max()>1e7:continue
    b=np.rint(x).astype(int);ok=((G-b)**2).sum(1)==R
    if ok.sum()>=10:sols[tuple(int(q) for q in b)]=ok
for b,ok in sols.items():print(b,ok.sum(),all(lo<=q<=hi for q in b))
true=[b for b,ok in sols.items() if ok.sum()==17];false=[b for b,ok in sols.items() if ok.sum()==15]
assert len(true)==1 and len(false)==1
badr=[s['id'] for k,s in enumerate(S) if not sols[true[0]][k] and not sols[false[0]][k]];assert len(badr)==3
a1=f"{','.join(map(str,true[0]))}|{','.join(sorted(bad))}|{','.join(sorted(badr))}"
gl=[tuple(p) for p in Cl['global']];out=[]
for sc in sorted(Cl['scans'],key=lambda s:s['id']):
    found=[]
    for p,sg,M in perms:
        P=np.array(sc['points'])@M.T
        c=collections.Counter((g[0]-q[0],g[1]-q[1],g[2]-q[2]) for q in P.tolist() for g in gl)
        tr,n=c.most_common(1)[0]
        if n>=Cl['matching_points']:found.append((p,sg,tr))
    assert len(found)==1,found
    p,sg,tr=found[0];out.append(f"{sc['id']}:{','.join(map(str,[*p,*sg,*tr]))}")
a1=f"{','.join(map(str,true[0]))}|{','.join(sorted(bad))}|{','.join(sorted(s['id'] for k,s in enumerate(S) if not sols[true[0]][k]))}"
finish(11,[a1,';'.join(out)])
