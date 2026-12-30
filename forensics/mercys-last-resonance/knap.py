import numpy as np
MASK64=(1<<64)-1
def subset_sums(ws):
    s=np.zeros(1,dtype=np.uint64)
    for w in ws:
        s=np.concatenate([s,s+np.uint64(w)])  # index bit i <-> item i
    return s
def pairs_with_low(LA,LB_sorted,lowB,r,mask):
    t=(np.uint64(r)-LA)&np.uint64(mask)
    st=np.searchsorted(lowB,t,'left'); en=np.searchsorted(lowB,t,'right')
    cnt=en-st; tot=int(cnt.sum())
    if tot==0: return np.zeros(0,np.uint64),np.zeros(0,np.int64),np.zeros(0,np.int64)
    ia=np.repeat(np.arange(len(LA)),cnt)
    off=np.arange(tot)-np.repeat(np.cumsum(cnt)-cnt,cnt)
    ib=np.repeat(st,cnt)+off
    return LA[ia]+LB_sorted[ib],ia,ib
def solve_subset_sum(weights,target,kbits=14):
    """Schroeppel-Shamir style 4-list MITM on values mod 2^64, exact check on full ints."""
    n=len(weights); q=n//4; parts=[weights[i*q:(i+1)*q] if i<3 else weights[3*q:] for i in range(4)]
    w64=[[w&MASK64 for w in p] for p in parts]
    L=[subset_sums(p) for p in w64]
    mask=(1<<kbits)-1
    ordB=np.argsort(L[1]&np.uint64(mask),kind='stable'); LB=L[1][ordB]; lowB=LB&np.uint64(mask)
    ordD=np.argsort(L[3]&np.uint64(mask),kind='stable'); LD=L[3][ordD]; lowD=LD&np.uint64(mask)
    T=np.uint64(target&MASK64)
    sols=[]
    for r in range(mask+1):
        left,ia,ib=pairs_with_low(L[0],LB,lowB,r,mask)
        if len(left)==0: continue
        right,ic,idd=pairs_with_low(L[2],LD,lowD,(int(T)-r)&mask,mask)
        if len(right)==0: continue
        need=T-right
        o=np.argsort(need); ns=need[o]
        pos=np.searchsorted(ns,left); pos[pos>=len(ns)]=0
        hit=np.nonzero(ns[pos]==left)[0]
        for x in hit:
            for a_i in [x]:
                for c_i in np.nonzero(need==left[x])[0]:
                    idx=[int(ia[a_i]),int(ordB[ib[a_i]]),int(ic[c_i]),int(ordD[idd[c_i]])]
                    bits=[]
                    for k,p in enumerate(parts): bits+= [(idx[k]>>i)&1 for i in range(len(p))]
                    if sum(b*w for b,w in zip(bits,weights))==target: sols.append(bits)
    return sols
