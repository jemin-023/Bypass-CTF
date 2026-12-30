from lib2 import *
M=[int(x,16) for x in B['mask_rows']];out=b''
for obs in B['observations']:
    piv={}
    for r,v in obs:
        a=M[r]|v<<64
        # low 64 bits = coefficients
        for p,q in piv.items():
            if a>>p&1:a^=q
        c=a&(1<<64)-1
        if not c:
            if a:print('contradiction')
            continue
        p=c.bit_length()-1
        for k in piv:
            if piv[k]>>p&1:piv[k]^=a
        piv[p]=a
    print('rank',len(piv))
    out+=sum((q>>64)<<p for p,q in piv.items()).to_bytes(8,'little')
out=out[:cfg['dispatch_bytes']];print(out,zlib.crc32(out)==cfg['dispatch_crc'])
ans2(0,out)
