import random, hashlib
from fractions import Fraction as Fr
def gauss(A,b):
    n=len(A); M=[[Fr(t) for t in r]+[Fr(v)] for r,v in zip(A,b)]
    for c in range(n):
        pr=next((i for i in range(c,n) if M[i][c]!=0),None)
        if pr is None: return None
        M[c],M[pr]=M[pr],M[c]
        for i in range(n):
            if i!=c and M[i][c]!=0:
                f=M[i][c]/M[c][c]; M[i]=[a-f*bb for a,bb in zip(M[i],M[c])]
    return [M[i][n]/M[i][i] for i in range(n)]
def solve(j):
    d=j['evidence'][0]['json']
    C=[(x,y,Fr(u),Fr(v)) for x,y,u,v in d['control']]
    def H(h,x,y):
        a,b,c,dd,e,f,g,hh=h; den=g*x+hh*y+101
        return None if den==0 else ((a*x+b*y+c)/den,(dd*x+e*y+f)/den)
    rng=random.Random(19); best=None
    for it in range(300):
        A=[];bb=[]
        for x,y,u,v in rng.sample(C,4):
            A.append([x,y,1,0,0,0,-u*x,-u*y]); bb.append(101*u)
            A.append([0,0,0,x,y,1,-v*x,-v*y]); bb.append(101*v)
        h=gauss(A,bb)
        if h is None: continue
        err=sum(H(h,x,y)!=(u,v) for x,y,u,v in C)
        if best is None or err<best[0]: best=(err,h)
        if err<=5: break
    assert best[0]<=5
    tgt=(Fr(d['photograph'][0]),Fr(d['photograph'][1]))
    hits=[(x,y) for x in range(1,12) for y in range(1,12) if H(best[1],x,y)==tgt]
    assert len(hits)==1
    s=f'{hits[0][0]},{hits[0][1]}'
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
