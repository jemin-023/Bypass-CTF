import itertools, zlib
from fractions import Fraction
def canon(lengths):
    syms=sorted(lengths,key=lambda c:(lengths[c],c)); code=0; prev=None; tbl={}
    for s in syms:
        L=lengths[s]
        if prev is not None: code=(code+1)<<(L-prev)
        tbl[format(code,f'0{L}b')]=s; prev=L
    return tbl
def solve(j):
    d=j['evidence'][0]['json']; pl=d['partial_lengths']; K=d['lanes']
    miss=sorted(c for c,v in pl.items() if v is None)
    tx=[int(c) for c in d['transmitted_bits']]; n=len(tx)
    lane_len=[len(range(k,n,K)) for k in range(K)]
    pos=[]  # transmitted index -> raw index
    for k in range(K): pos+=list(range(k,n,K))
    def bursts(w):
        for L in d['burst_lengths']:
            for s in range(w[0],w[1]-L+1): yield s,L
    sols=[]
    for perm in set(itertools.permutations(d['erased_length_multiset'])):
        lens=dict(pl); lens.update(zip(miss,perm))
        if sum(Fraction(1,2**v) for v in lens.values())!=1: continue
        tbl=canon(lens); maxL=max(lens.values())
        for b1 in bursts(d['burst_windows'][0]):
            for b2 in bursts(d['burst_windows'][1]):
                t=tx[:]
                for s,L in (b1,b2):
                    for i in range(s,s+L): t[i]^=1
                raw=[0]*n
                for i,b in enumerate(t): raw[pos[i]]=b
                out=[]; cur=''; ok=True
                for b in raw:
                    cur+='01'[b]
                    if cur in tbl: out.append(tbl[cur]); cur=''
                    elif len(cur)>maxL: ok=False;break
                if not ok or cur or len(out)!=d['plaintext_length']: continue
                m=''.join(out)
                if zlib.crc32(m.encode())==d['crc32']: sols.append((m,b1,b2,perm))
    assert len(sols)==1, sols
    m,b1,b2,perm=sols[0]
    return f'{m}|{b1[0]}:{b1[1]},{b2[0]}:{b2[1]}|'+','.join(f'{c}:{l}' for c,l in zip(miss,perm))
