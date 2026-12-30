from collections import Counter
from lib import *
def best_line(pts,p):
    cnt=Counter()
    for i in range(len(pts)):
        for k in range(i+1,len(pts)):
            (y1,e1),(y2,e2)=pts[i],pts[k]
            if y1==y2: continue
            al=(e2-e1)*pow(y2-y1,-1,p)%p; cnt[(al,(e1-al*y1)%p)]+=1
    (al,be),c=cnt.most_common(1)[0]
    inl=[i for i,(y,e) in enumerate(pts) if (al*y+be)%p==e]
    return al,be,inl
def poly_sqrt(D,p):
    """square root of polynomial D (exact square) over F_p, via power series from constant term."""
    D=ptrim([v%p for v in D]); n=len(D)
    k=0
    while D[k]==0: k+=1
    assert k%2==0; Ds=D[k:]; N=len(Ds)//2+1
    r0=sqrt_mod(Ds[0],p); assert r0
    R=[r0[0]]+[0]*(N-1)
    for i in range(1,N):
        s=sum(R[a]*R[i-a] for a in range(1,i))%p
        R[i]=((Ds[i] if i<len(Ds) else 0)-s)*pow(2*R[0],-1,p)%p
    R=[0]*(k//2)+R
    assert ptrim(pmul(R,R,p))==D, "not a square"
    return ptrim(R)
def solve_stream(s,p):
    C=s['calibration']
    ta,tb,ti=best_line([(r[0],r[1]) for r in C],p); ea,eb,ei=best_line([(r[2],r[3]) for r in C],p)
    unx=lambda t:(t-tb)*pow(ta,-1,p)%p; une=lambda e:(e-eb)*pow(ea,-1,p)%p
    xs=[unx(t) for t,_,_ in s['samples']]
    S,bS=bw_decode([(x,une(a)) for x,(_,a,_) in zip(xs,s['samples'])],10,p)
    P,bP=bw_decode([(x,une(b)) for x,(_,_,b) in zip(xs,s['samples'])],19,p)
    D=[(a-4*b)%p for a,b in zip((pmul(S,S,p)+[0]*19)[:19],P)]
    R=poly_sqrt(D,p); R=(R+[0]*10)[:10]
    i2=pow(2,-1,p)
    F=[(a+b)*i2%p for a,b in zip(S,R)]; G=[(a-b)*i2%p for a,b in zip(S,R)]
    info=dict(tag=(ta,tb,len(ti)),export=(ea,eb,len(ei)),badS=bS,badP=bP)
    return F,G,info
