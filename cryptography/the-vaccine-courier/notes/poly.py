def interp(pts,P):
    k=len(pts); coef=[0]*k
    for i,(xi,yi) in enumerate(pts):
        num=[1]; den=1
        for j,(xj,_) in enumerate(pts):
            if j==i: continue
            num=[(a-xj*b)%P for a,b in zip([0]+num,num+[0])]; den=den*(xi-xj)%P
        f=yi*pow(den,-1,P)%P
        coef=[(a+f*b)%P for a,b in zip(coef,num)]
    return coef
def ev(c,x,P):
    r=0
    for a in reversed(c): r=(r*x+a)%P
    return r
