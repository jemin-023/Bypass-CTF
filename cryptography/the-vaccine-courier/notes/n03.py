import base64, json, zlib, numpy as np
def chip_bounds(nchips,base,per):
    L=np.full(nchips,base); L[per-1::per]+=1
    st=np.concatenate([[0],np.cumsum(L)])
    return st
def pilot_timing(pil):
    runs=[];c=1
    for a,b in zip(pil,pil[1:]):
        if (a>0)==(b>0): c+=1
        else: runs.append(c);c=1
    runs.append(c)
    base=min(runs); idx=[i+1 for i,r in enumerate(runs) if r==base+1]
    per=idx[0]; assert all(i%per==0 for i in idx)
    return base,per
def ham_dec(w):  # w list of 7 bits, positions 1..7
    s=0
    for p in range(1,8):
        if w[p-1]: s^=p
    w=list(w)
    if s: w[s-1]^=1
    return [w[2],w[4],w[5],w[6]],s
def solve(j):
    cap=np.frombuffer(base64.b64decode(j['evidence'][0]['base64']),'<i2').astype(np.int64)
    pil=np.frombuffer(base64.b64decode(j['evidence'][1]['base64']),'<i2').astype(np.int64)
    r=j['evidence'][2]['json']; sync=[int(c) for c in r['sync']]
    base,per=pilot_timing(pil)
    assert base in r['base_candidates'] and per in r['extra_period_candidates']
    nb=r['payload_bytes']*2*7; nbits=len(sync)+nb; nch=nbits*31
    st=chip_bounds(nch,base,per)
    cs=np.concatenate([[0],np.cumsum(cap)])
    results=[]
    for s0 in range(r['start_interval'][0],r['start_interval'][1]+1):
        if s0+st[-1]>len(cap): break
        chips=cs[s0+st[1:]]-cs[s0+st[:-1]]
        C=chips.reshape(nbits,31)
        for ci,code in enumerate(r['chip_candidates']):
            soft=C@np.array(code)
            sc=sum(soft[i]*(1 if b else -1) for i,b in enumerate(sync))
            results.append((abs(sc),s0,ci,np.sign(sc),soft))
    results.sort(key=lambda t:-t[0])
    msgs=[]
    for score,s0,ci,pol,soft in results[:6]:
        bits=[1 if v*pol>0 else 0 for v in soft]
        if bits[:16]!=sync: continue
        pay=bits[16:]; ncw=nb//7
        words=[[pay[i*ncw+c] for i in range(7)] for c in range(ncw)]
        nib=[]; 
        for w in words: d,_=ham_dec(w); nib.append(d)
        bs=bytes(int(''.join(map(str,nib[2*k]+nib[2*k+1])),2) for k in range(ncw//2))
        if zlib.crc32(bs[:32])==int.from_bytes(bs[32:],'big'):
            msgs.append((s0,ci,bs[:32].decode()))
    assert len({m[2] for m in msgs})==1, msgs
    return msgs[0][2]
