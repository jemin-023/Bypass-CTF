def solve_gf2(rows, rhs, nvars):
    """rows: list of int bitmasks; returns one solution (int) or None, plus rank"""
    piv={}  # pivot bit -> (row,rhs)
    for r,b in zip(rows,rhs):
        for p,(pr,pb) in piv.items():
            if r>>p&1: r^=pr; b^=pb
        if r==0:
            if b: return None,len(piv)
            continue
        p=r.bit_length()-1
        for q,(qr,qb) in list(piv.items()):
            if qr>>p&1: piv[q]=(qr^r,qb^b)
        piv[p]=(r,b)
    x=0
    for p,(pr,pb) in piv.items():
        if pb: x|=1<<p
    return x,len(piv)
