import json,zlib,random,numpy as np
E={e['name']:e['json'] for e in json.load(open('note6.json'))['evidence']}
c=E['impulse-calibration.json'];g=E['shuffled-ring.json'];print({k:v for k,v in c.items() if k!='trials'},{k:v for k,v in g.items() if k!='samples'})
X=np.array([t[0]+[1] for t in c['trials']]);y=np.array([t[1] for t in c['trials']]);random.seed(1)
F={}
for _ in range(20000):
    s=random.sample(range(len(y)),9)
    try:w=np.linalg.solve(X[s][:,1:].astype(float),y[s]-X[s][:,0])
    except Exception:continue
    r=np.rint(w).astype(int)
    if abs(r[:8]).max()>3 or abs(r[8])>50 or abs(w-r).max()>1e-5:continue
    k=(1,)+tuple(map(int,r));F[k]=int((X@np.array(k)!=y).sum())
F={k:v for k,v in F.items() if v==c['faults']};print(F)
for k in F:
    S=g['samples'];n=len(S)
    for rot in range(n):
        h=list(g['history_oldest_first']);m=[]
        for x in S[rot:]+S[:rot]:
            v=x-k[9]-sum(k[j]*h[-j] for j in range(1,9))
            if not 0<=v<128:break
            h.append(v);m.append(v)
        if len(m)==n and zlib.crc32(bytes(m))==g['message_crc32']:
            print(rot,bytes(m));open('a6.txt','w').write(bytes(m).decode()+'|'+','.join(map(str,k)))
