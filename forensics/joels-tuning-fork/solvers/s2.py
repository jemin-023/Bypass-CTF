import json,numpy as np,itertools,zlib
d=json.load(open('pages/page02.txt'));ev={e['name']:e['json'] for e in d['evidence']}
T=ev['impulse-calibration.json']['trials']
X=np.array([t[0] for t in T]);Y=np.array([t[1] for t in T])
best=None
grid=np.array(list(itertools.product(range(-3,4),repeat=8)))  # c1..c8
C=np.hstack([np.ones((len(grid),1),int),grid])
R=Y[None,:]-C@X.T   # residual = bias
for i in range(0,len(C),1):
    pass
# mode count per row
Rs=np.sort(R,axis=1)
# count max run
best=[]
for j in range(0,len(C),200000):
    blk=Rs[j:j+200000]
    eq=(blk[:,1:]==blk[:,:-1])
    # run length via cumulative
    import numpy as _n
    run=_n.zeros(blk.shape,int)
    for k in range(1,blk.shape[1]):
        run[:,k]=_n.where(eq[:,k-1],run[:,k-1]+1,0)
    m=run.max(1)
    idx=_n.argsort(-m)[:3]
    for ii in idx: best.append((m[ii]+1,j+ii))
best.sort(reverse=True);print(best[:5])
cnt,ix=best[0];c=C[ix];r=R[ix];vals,cn=np.unique(r,return_counts=True);b=vals[cn.argmax()]
print('kernel',c.tolist(),'bias',b,'matches',cn.max())
ring=ev['shuffled-ring.json'];S=ring['samples'];H=ring['history_oldest_first']
for rot in range(len(S)):
    y=S[rot:]+S[:rot]
    x=list(H)
    for t in range(len(y)):
        past=x[::-1][:8]  # newest-first previous samples
        v=y[t]-b-sum(c[k+1]*past[k] for k in range(8))
        x.append(int(v))
    msg=x[8:]
    if all(0<=v<256 for v in msg):
        m=bytes(msg)
        if zlib.crc32(m)==ring['message_crc32']:
            print('rot',rot,m)
            ans=m.decode()+'|'+','.join(map(str,list(c)+[b]));print(repr(ans))
