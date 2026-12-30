def solve(j):
    d=j['evidence'][0]['json']; W=d['width']; MASK=(1<<W)-1
    def F(rule,B,orient):
        out=0
        for i in range(W):
            l=B>>((i-1)%W)&1; c=B>>i&1; r=B>>((i+1)%W)&1
            if orient: l,r=r,l
            if rule>>(4*l+2*c+r)&1: out|=1<<i
        return out
    def rot(x,k,dirn):  # dirn 0: cell i <- cell i+k (shift toward bit0); 1: integer rotl
        k%=W
        if dirn==0: return ((x>>k)|(x<<(W-k)))&MASK
        return ((x<<k)|(x>>(W-k)))&MASK
    sols=[]
    for orient in (0,1):
        for rule in range(256):
            res=[]
            for c in d['calibration']:
                A,B=c['initial']
                for _ in range(c['steps']): A,B=B,A^F(rule,B,orient)
                res.append((A,B,c['exported']))
            for dirn in (0,1):
                for k in range(W):
                    if all([rot(A,k,dirn),rot(B,k,dirn)]==e for A,B,e in res):
                        sols.append((orient,rule,dirn,k))
    # canonical convention: orient 0 (left = lower index), choose solution
    outs=set()
    for orient,rule,dirn,k in sols:
        A,B=(rot(x,-k,dirn) for x in d['exported_terminal'])
        for _ in range(d['main_steps']): A,B=B^F(rule,A,orient),A
        outs.add((orient,rule,dirn,k,A,B))
    return sorted({f'{rule},{k},{A},{B}' for o,rule,dn,k,A,B in outs})
