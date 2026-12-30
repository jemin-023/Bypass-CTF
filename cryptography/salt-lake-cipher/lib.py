import json, hashlib, hmac
def canon(o): return json.dumps(o,separators=(',',':'),ensure_ascii=True)
def stream_xor(key,nonce,ct):
    ks=bytearray(); c=0
    while len(ks)<len(ct):
        ks+=hmac.new(key,nonce+c.to_bytes(4,'big'),hashlib.sha256).digest(); c+=1
    return bytes(a^b for a,b in zip(ct,ks))
def open_page(ans,page):
    key=hashlib.sha256(canon(ans).encode()).digest()
    pt=stream_xor(key,bytes.fromhex(page['nonce']),bytes.fromhex(page['ciphertext']))
    return pt if hashlib.sha256(pt).hexdigest()==page['digest'] else None
# --- modular linear algebra ---
def rref(A,p):
    A=[[v%p for v in r] for r in A]; m=len(A); n=len(A[0]) if m else 0
    piv=[]; r=0
    for c in range(n):
        k=next((i for i in range(r,m) if A[i][c]),None)
        if k is None: continue
        A[r],A[k]=A[k],A[r]; inv=pow(A[r][c],-1,p); A[r]=[v*inv%p for v in A[r]]
        for i in range(m):
            if i!=r and A[i][c]:
                f=A[i][c]; A[i]=[(v-f*w)%p for v,w in zip(A[i],A[r])]
        piv.append(c); r+=1
        if r==m: break
    return A[:r],piv
def nullspace(A,p):
    n=len(A[0]); R,piv=rref(A,p); free=[c for c in range(n) if c not in piv]; basis=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(piv): v[c]=(-R[i][f])%p
        basis.append(v)
    return basis
def solve_lin(A,b,p):
    R,piv=rref([r+[bb] for r,bb in zip(A,b)],p); n=len(A[0])
    if n in piv: return None
    x=[0]*n
    for i,c in enumerate(piv): x[c]=R[i][n]
    return x
def matmul(A,B,p): return [[sum(A[i][k]*B[k][j] for k in range(len(B)))%p for j in range(len(B[0]))] for i in range(len(A))]
def det(M,p):
    M=[r[:] for r in M]; n=len(M); d=1
    for c in range(n):
        k=next((i for i in range(c,n) if M[i][c]%p),None)
        if k is None: return 0
        if k!=c: M[c],M[k]=M[k],M[c]; d=-d
        d=d*M[c][c]%p; inv=pow(M[c][c],-1,p)
        for i in range(c+1,n):
            f=M[i][c]*inv%p; M[i]=[(a-f*b)%p for a,b in zip(M[i],M[c])]
    return d%p
def peval(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
def pmul(a,b,p):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[i+j]=(out[i+j]+x*y)%p
    return out
def pdivmod(num,den,p):
    num=[v%p for v in num]
    while den and den[-1]%p==0: den=den[:-1]
    if len(num)<len(den): return [0],num
    out=[0]*(len(num)-len(den)+1); inv=pow(den[-1],-1,p)
    for i in range(len(num)-len(den),-1,-1):
        q=num[i+len(den)-1]*inv%p; out[i]=q
        for j,d in enumerate(den): num[i+j]=(num[i+j]-q*d)%p
    return out,num[:len(den)-1]
def bw_decode(pts,k,p,maxe=None):
    """Berlekamp-Welch: points (x,y); poly of <k coeffs; returns (coeffs, error_positions)."""
    n=len(pts); maxe=(n-k)//2 if maxe is None else maxe
    for e in range(0,maxe+1):
        A=[];b=[]
        for x,y in pts:
            A.append([pow(x,j,p) for j in range(k+e)]+[(-y*pow(x,j,p))%p for j in range(e)]); b.append(y*pow(x,e,p)%p)
        sol=solve_lin(A,b,p)
        if sol is None: continue
        Qp=sol[:k+e]; E=sol[k+e:]+[1]
        f,rem=pdivmod(Qp,E,p)
        if any(rem): continue
        f=(f+[0]*k)[:k]
        bad=[i for i,(x,y) in enumerate(pts) if peval(f,x,p)!=y%p]
        if len(bad)<=maxe: return f,bad
    return None,None
def sqrt_mod(a,p):
    a%=p
    if a==0: return [0]
    if pow(a,(p-1)//2,p)!=1: return []
    if p%4==3: r=pow(a,(p+1)//4,p); return sorted({r,p-r})
    q,s=p-1,0
    while q%2==0: q//=2; s+=1
    z=2
    while pow(z,(p-1)//2,p)!=p-1: z+=1
    m,c,t,r=s,pow(z,q,p),pow(a,q,p),pow(a,(q+1)//2,p)
    while t!=1:
        i,tt=0,t
        while tt!=1: tt=tt*tt%p; i+=1
        b=pow(c,1<<(m-i-1),p); m,c,t,r=i,b*b%p,t*b*b%p,r*b%p
    return sorted({r,p-r})
def crt(rs,ms):
    x,M=0,1
    for r,m in zip(rs,ms):
        t=((r-x)*pow(M,-1,m))%m; x+=M*t; M*=m
    return x%M,M
from math import isqrt
def bsgs(g,y,p,order=None):
    n=order or p-1; m=isqrt(n)+1
    tbl={}; e=1
    for j in range(m):
        tbl.setdefault(e,j); e=e*g%p
    f=pow(g,-m,p); gam=y%p
    for i in range(m+1):
        if gam in tbl: return (i*m+tbl[gam])%n
        gam=gam*f%p
    return None
def ec_add(P,Q,a,p):
    if P is None: return Q
    if Q is None: return P
    if P[0]==Q[0] and (P[1]+Q[1])%p==0: return None
    if P==Q: l=(3*P[0]*P[0]+a)*pow(2*P[1],-1,p)%p
    else: l=(Q[1]-P[1])*pow(Q[0]-P[0],-1,p)%p
    x=(l*l-P[0]-Q[0])%p; return (x,(l*(P[0]-x)-P[1])%p)
def ec_mul(k,P,a,p):
    R=None
    while k:
        if k&1: R=ec_add(R,P,a,p)
        P=ec_add(P,P,a,p); k>>=1
    return R
def ptrim(a):
    a=list(a)
    while len(a)>1 and a[-1]==0: a.pop()
    return a
def pgcd(a,b,p):
    a=ptrim([v%p for v in a]); b=ptrim([v%p for v in b])
    while b!=[0]:
        _,r=pdivmod(a,b,p); a,b=b,ptrim(r) if r else [0]
    inv=pow(a[-1],-1,p); return [v*inv%p for v in a]
def minv(M,p):
    n=len(M); R,piv=rref([r+[int(i==j) for j in range(n)] for i,r in enumerate(M)],p)
    assert piv==list(range(n)); return [r[n:] for r in R]
def mulmat(A,mod,p):
    """matrix of X -> A*X mod (monic mod), columns = images of t^j."""
    n=len(mod)-1; cols=[]
    for j in range(n):
        e=[0]*j+[1]; _,r=pdivmod(pmul(A,e,p),mod,p); r=(r+[0]*n)[:n]; cols.append(r)
    return [[cols[j][i] for j in range(n)] for i in range(n)]
def compose_trunc(F,G,N,p):
    res=[0]*N; pw=[1]+[0]*(N-1)
    for k,c in enumerate(F):
        if k>0: pw=pmul(pw,G,p)[:N]; pw+=[0]*(N-len(pw))
        if c:
            for i in range(N): res[i]=(res[i]+c*pw[i])%p
    return res
def series_reverse(F,N,p):
    G=[0]*N; inv=pow(F[1],-1,p)
    for k in range(1,N):
        c=compose_trunc(F,G,k+1,p)[k]
        G[k]=((1 if k==1 else 0)-c)*inv%p
    return G
def sinv(a,N,p):
    """inverse of power series a (a[0]!=0) mod x^N"""
    a=(a+[0]*N)[:N]; b=[pow(a[0],-1,p)]+[0]*(N-1)
    for k in range(1,N):
        s=sum(a[i]*b[k-i] for i in range(1,k+1))%p
        b[k]=(-s*b[0])%p
    return b
