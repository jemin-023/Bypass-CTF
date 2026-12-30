import random, zlib
from collections import Counter
from notes.modlin import inv_mat, matmul, matvec
def solve(j):
    cal=j['evidence'][0]['json']; cap=j['evidence'][1]['json']; p=cal['modulus']; n=6
    perm=[]
    for s in range(n):
        c=Counter(l['canonical'].index(l['exported'][s]) for l in cal['channel_labels'] if l['exported'][s] in l['canonical'])
        perm.append(c.most_common(1)[0][0])
    assert sorted(perm)==list(range(n))
    def canon(ex):
        y=[0]*n
        for s in range(n): y[perm[s]]=ex[s]
        return y
    S=[(smp['id'],smp['stimulus']+[1],canon(smp['exported'])) for smp in cal['samples']]
    rng=random.Random(4); found=set()
    for it in range(3000):
        sub=rng.sample(S,n+1); X=[x for _,x,_ in sub]; Xi=inv_mat(X,p)
        if Xi is None: continue
        Y=[y for _,_,y in sub]
        Bt=matmul(Xi,Y,p)   # X*Bt=Y, Bt is 7x6
        bad=[i for i,x,y in S if [sum(x[k]*Bt[k][c] for k in range(n+1))%p for c in range(n)]!=y]
        if len(bad)==cal['sample_faults']: found.add((tuple(map(tuple,Bt)),tuple(bad)))
        if found and it>300: break
    assert len(found)==1, len(found)
    Bt,bad=found.pop()
    A=[[Bt[k][c] for k in range(n)] for c in range(n)]; cvec=[Bt[n][c] for c in range(n)]
    Ai=inv_mat(A,p); prev=cap['initial_feedback']; out=''
    for blk in cap['blocks']:
        y=canon(blk); u=matvec(Ai,[(a-b)%p for a,b in zip(y,cvec)],p)
        x=[(a-b)%p for a,b in zip(u,prev)]; out+=''.join(cap['alphabet'][v] for v in x); prev=y
    assert zlib.crc32(out.encode())==cap['crc32'], out
    return out+'|'+','.join(sorted(bad))
