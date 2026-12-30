import json,itertools,zlib
d=json.load(open('pages/page16.txt'));t=d['evidence'][0]['json']
pl=t['partial_lengths'];miss=sorted(k for k,v in pl.items() if v is None)
tb=t['transmitted_bits'];n=len(tb)
def canon(L):
    items=sorted(L.items(),key=lambda kv:(kv[1],kv[0]));code=0;prev=items[0][1];tab={}
    for i,(c,l) in enumerate(items):
        if i: code+=1
        code<<=(l-prev);prev=l
        tab[format(code,'0%db'%l)]=c
    return tab
# deinterleave mapping: lanes by position mod 4, concatenated lane order
lane_pos=[i for r in range(4) for i in range(r,n,4)]
def deint(bits):
    raw=['']*n
    for k,i in enumerate(lane_pos): raw[i]=bits[k]
    return ''.join(raw)
def decode(raw,tab):
    out=[];cur=''
    for b in raw:
        cur+=b
        if cur in tab: out.append(tab[cur]);cur=''
        if len(cur)>8: return None
    return ''.join(out) if cur=='' else None
def bursts(w):
    for L in t['burst_lengths']:
        for s in range(w[0],w[1]-L+1): yield s,L
sols=[]
for perm in itertools.permutations(t['erased_length_multiset']):
    L=dict(pl);L.update(zip(miss,perm))
    if sum(2**-l for l in L.values())!=1: continue
    tab=canon(L)
    for s1,l1 in bursts(t['burst_windows'][0]):
        for s2,l2 in bursts(t['burst_windows'][1]):
            b=list(tb)
            for s,l in ((s1,l1),(s2,l2)):
                for i in range(s,s+l): b[i]='1' if b[i]=='0' else '0'
            m=decode(deint(''.join(b)),tab)
            if m and len(m)==t['plaintext_length'] and zlib.crc32(m.encode())==t['crc32']:
                sols.append((m,s1,l1,s2,l2,perm))
print(len(sols))
for m,s1,l1,s2,l2,perm in sols:
    ans='%s|%d:%d,%d:%d|%s'%(m,s1,l1,s2,l2,','.join('%s:%d'%(c,l) for c,l in sorted(zip(miss,perm))));print(ans)
open('a16.txt','w').write(ans)
