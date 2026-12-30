from lib import *
J=note(8)['evidence'][0]['json'];n=169;K={int(k):v for k,v in J['known'].items()}
u=[i for i in range(n) if i not in K];ix={c:i for i,c in enumerate(u)};m=len(u);piv={}
for q in J['parities']:
    v=q['parity']<<m
    for c in q['cells']: v^=(K[c]<<m) if c in K else 1<<ix[c]
    for p,r in piv.items():
        if v>>p&1: v^=r
    lo=v&((1<<m)-1)
    if not lo: assert v==0; continue
    p=lo.bit_length()-1
    for k in piv:
        if piv[k]>>p&1: piv[k]^=v
    piv[p]=v
free=[i for i in range(m) if i not in piv];print(m,'free',len(free))
for a in range(1<<len(free)):
    x=0
    for i,f in enumerate(free): x|=(a>>i&1)<<f
    y=x
    for p,r in piv.items(): y|=((r>>m&1)^((r&x).bit_count()&1))<<p
    s=''.join(str(K[c] if c in K else y>>ix[c]&1) for c in range(n))
    if zlib.crc32(s.encode())==J['checksum']: print('crc ok');ans(8,s)
