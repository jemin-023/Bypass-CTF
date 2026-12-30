import json,numpy as np,itertools,zlib
d=json.load(open('pages/page04.txt'));ev={e['name']:e['json'] for e in d['evidence']}
def enc(n):
    d1,d2,d3,d4=(n>>3)&1,(n>>2)&1,(n>>1)&1,n&1
    p1=d1^d2^d4;p2=d1^d3^d4;p4=d2^d3^d4
    return [p1,p2,d1,p4,d2,d3,d4]
T=ev['codebook-calibration.json']['training']
C=np.array([enc(n) for n,_ in T]);O=np.array([o for _,o in T])
# A[j,i,pol] agreement count of observed j with canonical i xor pol
A=np.zeros((7,7,2))
for j in range(7):
    for i in range(7):
        for p in (0,1): A[j,i,p]=np.sum(O[:,j]==(C[:,i]^p))
best=max(itertools.permutations(range(7)),key=lambda pm:sum(A[j,pm[j]].max() for j in range(7)))
pol=[int(A[j,best[j]].argmax()) for j in range(7)]
print(best,pol,[A[j,best[j],pol[j]] for j in range(7)],len(T))
errs=[(np.sum(O[k]!=(C[k][list(best)]^pol))) for k in range(len(T))];print('err dist',np.bincount(errs))
cap=ev['capture.json'];W=cap['word_count'];bits=np.array(list(cap['bits']),int).reshape(7,W)
tags={t['tag']:t['actual_plane'] for t in ev['codebook-calibration.json']['plane_tags']}
words=np.zeros((W,7),int)
for k,tg in enumerate(cap['planes']): words[:,tags[tg]]=bits[k]
nibs=[]
for w in words:
    can=[0]*7
    for j in range(7): can[best[j]]=w[j]^pol[j]
    s=0
    for pos in range(7):
        if can[pos]: s^=pos+1
    if s: can[s-1]^=1
    nibs.append((can[2]<<3)|(can[4]<<2)|(can[5]<<1)|can[6])
by=bytes((nibs[2*k]<<4)|nibs[2*k+1] for k in range(W//2))
msg,crc=by[:-4],by[-4:];print(msg,crc==zlib.crc32(msg).to_bytes(4,'big'))
ans=msg.decode()+'|'+','.join(map(str,best))+'|'+''.join(map(str,pol));print(ans);open('a4.txt','w').write(ans)
