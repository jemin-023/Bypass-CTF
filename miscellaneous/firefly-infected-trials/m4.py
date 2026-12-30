from lib2 import *
d=obs(4,1)[0];p={y:z for _,y,z in d['probes']};inv={z:y for y,z in p.items()}
c2=','.join(str(inv[t]) for t in d['target']);print(hashlib.sha256(c2.encode()).hexdigest()==d['answer_sha256'])
d=obs(4,0)[0];n=24
def pats(l):
    R=l['runs'];out=[]
    nn=R.count(None);rest=l['total']-sum(r or 0 for r in R)
    fills=[()] if nn==0 else [f for f in itertools.product(range(1,rest+1),repeat=nn) if sum(f)==rest]
    for f in fills:
        it=iter(f);r=[x if x else next(it) for x in R];sl=n-sum(r)-len(r)+1
        for c in itertools.combinations(range(sl+len(r)),len(r)):
            m=0;off=0
            for i,(q,x) in enumerate(zip(c,r)):
                m|=((1<<x)-1)<<(q-i+off+i);off+=x-0 if 0 else x-1+1-1+0;off+=0
                off+=1-1
            out.append(m)
    return out
# position of run i = (gaps before) + sum(prev runs) + i ; gaps before = c_i - i
def pats(l):
    R=l['runs'];out=[];rest=l['total']-sum(r or 0 for r in R);nn=R.count(None)
    for f in ([()] if not nn else [f for f in itertools.product(range(1,rest+1),repeat=nn) if sum(f)==rest]):
        it=iter(f);r=[x or next(it) for x in R];sl=n-sum(r)-len(r)+1
        for c in itertools.combinations(range(sl+len(r)),len(r)):
            m=0;s=0
            for q,x in zip(c,r):m|=((1<<x)-1)<<(q+s);s+=x
            out.append(m)
    return out
L=[pats(l) for l in d['rows']+d['columns']];print([len(x) for x in L]);F=(1<<n)-1
S=[];nodes=0
def prop(L):
    L=L[:];on=[0]*48;off=[0]*48;dirty=set(range(48))
    while dirty:
        i=dirty.pop();a,z=on[i],off[i]
        Q=[m for m in L[i] if m&a==a and not m&z]
        if not Q:return
        L[i]=Q;A=F;O=0
        for m in Q:A&=m;O|=m
        Z=F&~O;b=24 if i<24 else 0;k=i%24
        for j in range(n):
            if (A&~a)>>j&1 and not on[b+j]>>k&1:on[b+j]|=1<<k;dirty.add(b+j)
            if (Z&~z)>>j&1 and not off[b+j]>>k&1:off[b+j]|=1<<k;dirty.add(b+j)
        on[i]=A;off[i]=Z
    return L
def go(L):
    global nodes
    nodes+=1;L=prop(L)
    if L is None:return
    u=[i for i in range(48) if len(L[i])>1]
    if not u:
        g=[x[0] for x in L[:24]];h=(1<<12)-1
        q=[sum((r&h).bit_count() for r in g[:12]),sum((r>>12).bit_count() for r in g[:12]),sum((r&h).bit_count() for r in g[12:]),sum((r>>12).bit_count() for r in g[12:])]
        di=[sum(g[i]>>i&1 for i in range(n)),sum(g[i]>>(n-1-i)&1 for i in range(n))]
        if q==d['quadrants'] and di==d['diagonals']:S.append(''.join(str(r>>j&1) for r in g for j in range(n)))
        return
    i=min(u,key=lambda i:len(L[i]))
    for m in L[i]:M=L[:];M[i]=[m];go(M)
go(L);print(nodes,len(S))
multi(4,S,[c2])
