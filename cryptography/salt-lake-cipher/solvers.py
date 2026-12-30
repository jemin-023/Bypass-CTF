from itertools import combinations
from lib import *
def s_A01(o):
    p=o['p']; prs=o['pairs']; out=[]
    for sub in combinations(range(len(prs)),5):
        rows=[]
        for k in sub:
            A,B=prs[k]
            # (S A - B S)[i][j] = sum_k S[i][k]A[k][j] - B[i][k]S[k][j]
            for i in range(3):
                for j in range(3):
                    r=[0]*9
                    for t in range(3):
                        r[i*3+t]+=A[t][j]; r[t*3+j]-=B[i][t]
                    rows.append(r)
        ns=nullspace(rows,p)
        if len(ns)!=1 or ns[0][0]==0: continue
        v=ns[0]; inv=pow(v[0],-1,p); S=[x*inv%p for x in v]
        M=[S[0:3],S[3:6],S[6:9]]
        if det(M,p)==0: continue
        good=[k for k in range(len(prs)) if matmul(M,prs[k][0],p)==matmul(prs[k][1],M,p)]
        if len(good)==5 and S not in out: out.append(S)
    return out
def s_A02(o):
    P,Q=o['P'],o['Q']; n=len(P[0]); out=[]
    for v0 in range(n):
        S={0:v0}; st=[0]; ok=True
        while st and ok:
            x=st.pop()
            for Pi,Qi in zip(P,Q):
                y,val=Pi[x],Qi[S[x]]
                if y in S:
                    if S[y]!=val: ok=False;break
                else: S[y]=val; st.append(y)
                # inverse direction
            for Pi,Qi in zip(P,Q):
                pass
        if ok and len(S)==n and len(set(S.values()))==n: out.append([S[i] for i in range(n)])
    return out
def s_A03(o):
    p=o['p']; F,bad=bw_decode(o['samples'],16,p)
    assert len(bad)==7, bad
    g5=F[15]; G=[c*pow(g5,-1,p)%p for c in F]
    a=G[14]*pow(5,-1,p)%p; b=(G[13]-10*a*a)*pow(5,-1,p)%p
    h=[0,b,a,1]
    pw=[[1]]
    for _ in range(5): pw.append(pmul(pw[-1],h,p))
    A=[[ (pw[k]+[0]*16)[i] for k in range(6)] for i in range(16)]
    g=solve_lin(A,F,p); assert g is not None
    return [[h,g]]
def s_A04(o):
    p=o['p']; rows=o['rows']; out=[]; deg=11
    for drop in combinations(range(len(rows)),3):
        A=[];b=[]
        for i,(x,y,yd) in enumerate(rows):
            if i in drop: continue
            A.append([pow(x,j,p) for j in range(deg+1)]); b.append(y)
            A.append([j*pow(x,j-1,p)%p if j else 0 for j in range(deg+1)]); b.append(yd)
        s=solve_lin(A,b,p)
        if s is not None:
            R,piv=rref(A,p)
            if len(piv)==deg+1 and s not in out: out.append(s)
    return out
def newton_e(ps,p):
    n=len(ps); e=[1]
    for k in range(1,n+1):
        s=sum((-1)**(i-1)*e[k-i]*ps[i-1] for i in range(1,k+1))
        e.append(s*pow(k,-1,p)%p)
    return e
def charpoly_from_traces(ps,p):
    e=newton_e(ps,p); n=len(ps)
    # x^n - e1 x^{n-1} + e2 ... ; constant-first
    return [((-1)**(n-i))*e[n-i]%p for i in range(n)]+[1]
def s_A05(o):
    p=o['p']; c=charpoly_from_traces(o['traces'],p)
    r=[x for x in range(1,20000) if peval(c,x,p)==0]
    return [r]
from itertools import product
def s_A06(o):
    ps=[r[0] for r in o['rows']]; roots=[sqrt_mod(r[1],r[0]) for r in o['rows']]; out=[]
    for combo in product(*roots):
        N,_=crt(combo,ps)
        if N%o['check_modulus']==o['check']: out.append(N)
    return out
def s_A07(o):
    p,g=o['p'],o['g']; xs=[bsgs(g,y,p) for y in o['witnesses']]
    assert all(pow(g,x,p)==y for x,y in zip(xs,o['witnesses']))
    return [xs]
def sylvester(A,B,C,p):
    n,m=len(A),len(B); rows=[];b=[]
    for i in range(n):
        for j in range(m):
            r=[0]*(n*m)
            for t in range(n): r[t*m+j]+=A[i][t]
            for t in range(m): r[i*m+t]-=B[t][j]
            rows.append(r); b.append(C[i][j])
    return solve_lin(rows,b,p)
def s_A08(o): return [sylvester(o['A'],o['B'],o['C'],o['p'])]
def _hom(x,p): return (1,0) if x==p else (x,1)
def _dehom(v,p):
    X0,X1=v[0]%p,v[1]%p
    return p if X1==0 else X0*pow(X1,-1,p)%p
def mob_eq(x,y,p):
    X0,X1=_hom(x,p); Y0,Y1=_hom(y,p)
    return [Y1*X0,Y1*X1,-Y0*X0,-Y0*X1]
def mob_apply(M,x,p):
    X0,X1=_hom(x,p); return _dehom((M[0][0]*X0+M[0][1]*X1,M[1][0]*X0+M[1][1]*X1),p)
def s_A09(o):
    p=o['p']; pr=o['probes']; sols=[]
    for tri in combinations(range(len(pr)),3):
        ns=nullspace([mob_eq(*pr[i],p) for i in tri],p)
        if len(ns)!=1: continue
        a,b,c,d=ns[0]; M=[[a,b],[c,d]]
        if (a*d-b*c)%p==0: continue
        good=sum(mob_apply(M,x,p)==y for x,y in pr)
        if good==10:
            # normalize
            k=next(v for v in ns[0] if v); inv=pow(k,-1,p); key=tuple(v*inv%p for v in ns[0])
            if key not in [s[0] for s in sols]: sols.append((key,M))
    out=[]
    for key,M in sols:
        e=o['steps']; R=[[1,0],[0,1]]; B=M
        while e:
            if e&1: R=matmul(R,B,p)
            B=matmul(B,B,p); e>>=1
        out.append([mob_apply(R,t,p) for t in o['target']])
    return out
def s_A10(o):
    p,a=o['p'],o['a']; G=tuple(o['G']); tbl={}; R=None
    for k in range(16000):
        tbl.setdefault(R,[]).append(k); R=ec_add(R,G,a,p)
    res=[]
    for P in o['points']:
        ks=tbl.get(tuple(P) if P is not None else None,[]); assert len(ks)==1,ks; res.append(ks[0])
    return [res]
def s_A11(o): return [pgcd(o['A'],o['B'],o['p'])]
def s_A12(o):
    p=o['p']; n=len(o['left'][0])
    ann=nullspace(o['left'],p)+nullspace(o['right'],p)
    I=nullspace(ann,p) if ann else [[int(i==j) for j in range(n)] for i in range(n)]
    R,_=rref(I,p); return [R]
def s_A13(o):
    p=o['p']; A=[];b=[]
    for M,dv in o['probes']:
        d=det(M,p); Mi=minv(M,p); adj=[[Mi[i][j]*d%p for j in range(4)] for i in range(4)]
        A.append([adj[j][i] for i in range(4) for j in range(4)]); b.append((dv-d)%p)
    x=solve_lin(A,b,p); assert len(rref(A,p)[1])==16
    return [x]
def s_A14(o):
    p,d=o['p'],o['d']; rows=o['rows']; deg=6
    def emul(x,y): return ((x[0]*y[0]+d*x[1]*y[1])%p,(x[0]*y[1]+x[1]*y[0])%p)
    eqs=[]
    for (x,y) in rows:
        pw=[(1,0)]
        for _ in range(deg): pw.append(emul(pw[-1],x))
        # c_k=(u_k,v_k): c_k*pw_k = (u a + d v b, u b + v a)
        r0=[];r1=[]
        for (a,b) in pw: r0+=[a,d*b%p]; r1+=[b,a]
        eqs.append(((r0,y[0]),(r1,y[1])))
    out=[]
    for drop in combinations(range(len(rows)),3):
        A=[];bb=[]
        for i,e in enumerate(eqs):
            if i in drop: continue
            for r,v in e: A.append(r); bb.append(v)
        s=solve_lin(A,bb,p)
        if s is not None:
            c=[[s[2*k],s[2*k+1]] for k in range(deg+1)]
            if c not in out: out.append(c)
    return out
def s_A15(o):
    p=o['p']; mod=[p-1,p-1]+[0]*15+[1]
    return [solve_lin(mulmat(o['A'],mod,p),o['B'],p)]
def s_A16(o):
    p=o['p']; rows=o['rows']; out=[]
    def eqs(x,y,yd):
        # unknowns P0..P4, Q1..Q3 ; Q0=1
        e1=[pow(x,j,p) for j in range(5)]+[(-y*pow(x,j,p))%p for j in range(1,4)]; b1=y%p
        e2=[j*pow(x,j-1,p)%p if j else 0 for j in range(5)]+[(-(yd*pow(x,j,p)+y*j*pow(x,j-1,p)))%p for j in range(1,4)]; b2=yd%p
        return [(e1,b1),(e2,b2)]
    E=[eqs(*r) for r in rows]
    def ok(s,i):
        return all(sum(a*b for a,b in zip(e,s))%p==bb for e,bb in E[i])
    for sub in combinations(range(len(rows)),4):
        A=[e for i in sub for e,_ in E[i]]; b=[bb for i in sub for _,bb in E[i]]
        s=solve_lin(A,b,p)
        if s is None or len(rref(A,p)[1])<8: continue
        good=[i for i in range(len(rows)) if ok(s,i)]
        if len(good)>=16:
            P=s[:5]; Q=[1]+s[5:]
            if pgcd(P,Q,p)!=[1]: continue
            if any(peval(Q,rows[i][0],p)==0 for i in good): continue
            c=[P,Q]
            if c not in out: out.append(c)
    return out
def homog_eqs(s,t,p):
    x,y,w=s; u,v,z=t
    # t x (H s) = 0 : rows of H: h0,h1,h2
    S=[x,y,w]; zero=[0,0,0]
    e1=[(v*a)%p for a in zero]  # placeholder
    r1=[0]*3+[(-z*a)%p for a in S]+[(v*a)%p for a in S]   # v*(h2.s) - z*(h1.s)
    r2=[(z*a)%p for a in S]+[0]*3+[(-u*a)%p for a in S]   # z*(h0.s) - u*(h2.s)
    r3=[(-v*a)%p for a in S]+[(u*a)%p for a in S]+[0]*3
    return [r1,r2,r3]
def s_A17(o, nfalse=7):
    p=o['p']; rows=o['rows']; n=len(rows); need=n-nfalse
    E=[homog_eqs(s,t,p) for s,t in rows]
    def inl(h): return [i for i in range(n) if all(sum(a*b for a,b in zip(r,h))%p==0 for r in E[i])]
    for sub in combinations(range(n),4):
        ns=nullspace([r for i in sub for r in E[i][:2]],p)
        if len(ns)!=1: continue
        good=inl(ns[0])
        if len(good)>=need:
            ns=nullspace([r for i in good for r in E[i]],p); assert len(ns)==1
            h=ns[0]; assert h[8]; inv=pow(h[8],-1,p); h=[v*inv%p for v in h]
            assert det([h[0:3],h[3:6],h[6:9]],p)
            return [h]
    return []
def s_A18(o):
    p,N=o['p'],o['truncation']; G=series_reverse(o['F'],N,p)
    assert compose_trunc(o['F'],G,N,p)==[0,1]+[0]*(N-2)
    return [G]
def s_A19(o):
    p=o['p']; M=o['M']; n=len(M); ev=o['eigenvalues']
    I=[[int(i==j) for j in range(n)] for i in range(n)]
    R=[[0]*n for _ in range(n)]
    for i,l in enumerate(ev):
        r=min(sqrt_mod(l,p)); T=I
        for j,m in enumerate(ev):
            if j==i: continue
            inv=pow(l-m,-1,p)
            T=matmul(T,[[(M[a][b]-m*(a==b))*inv%p for b in range(n)] for a in range(n)],p)
        R=[[(R[a][b]+r*T[a][b])%p for b in range(n)] for a in range(n)]
    assert matmul(R,R,p)==[[v%p for v in row] for row in M]
    return [[v for row in R for v in row]]
from collections import Counter
def s_A20(o):
    ms=Counter(o['pair_sums']); xs=[o['minimum']]; n=9
    while len(xs)<n:
        s=min(k for k,v in ms.items() if v>0); x=s-xs[0]
        for y in xs:
            ms[x+y]-=1; assert ms[x+y]>=0
        xs.append(x)
    assert sum(ms.values())==0 and xs[-1]==o['maximum'] and sum(xs)==o['total']
    return [sorted(xs)]
def s_A21(o):
    p=o['p']; A,B,U,V=o['A'],o['B'],o['U'],o['V']
    X=matmul(matmul(minv(A,p),U,p),minv(B,p),p)
    if matmul(matmul(B,X,p),A,p)!=V: return []
    return [[v for r in X for v in r]]
def s_A22(o):
    rs=[];ms=[]
    for p,q,g,y in o['rows']:
        x=bsgs(g,y,p,order=q); assert pow(g,x,p)==y; rs.append(x); ms.append(q)
    return [crt(rs,ms)[0]]
def s_A23(o):
    p=o['p']; F=o['polynomial']; fs=[]
    for b in range(p):
        for c in range(p):
            q=[c,b,1]
            if any(peval(q,x,p)==0 for x in range(p)): continue
            _,r=pdivmod(F,q,p)
            if not any(r): fs.append(q)
    prod=[1]
    for q in fs: prod=pmul(prod,q,p)
    assert len(fs)==7 and prod==[v%p for v in F]
    return [sorted(fs)]
def s_A24(o):
    p=o['p']; rows=o['rows']
    A,badA=bw_decode([(x,y) for x,y,_ in rows],8,p,maxe=0); assert badA==[]
    C,badC=bw_decode([(x,z) for x,_,z in rows],8,p); assert len(badC)==6
    i,v=o['B_anchor']; k=(C[i]-v)*pow(A[i],-1,p)%p
    B=[(c-k*a)%p for c,a in zip(C,A)]
    return [[k,A,B],[k]+A+B]
def s_A25(o):
    p=o['p']; rows=o['rows']
    e=[]
    for col,k in ((1,4),(2,7),(3,10)):
        f,bad=bw_decode([(r[0],r[col]) for r in rows],k,p); assert f is not None and len(bad)<=4; e.append(f)
    N=12
    def S(a): return (a+[0]*N)[:N]
    e1,e2,e3=map(S,e)
    def mul(a,b): return S(pmul(a,b,p))
    def T(z): # z^3 - e1 z^2 + e2 z - e3
        z2=mul(z,z); z3=mul(z2,z)
        return [(a-b+c-d)%p for a,b,c,d in zip(z3,mul(e1,z2),mul(e2,z),e3)]
    def Tz(z):
        z2=mul(z,z); return [(3*a-2*b+c)%p for a,b,c in zip(z2,mul(e1,z),e2)]
    c0=[z for z in range(p) if (z**3-e1[0]*z*z+e2[0]*z-e3[0])%p==0]
    assert len(c0)==3
    out=[]
    for c in c0:
        z=S([c])
        for _ in range(5):
            t=T(z); d=mul(t,sinv(Tz(z),N,p)); z=[(a-b)%p for a,b in zip(z,d)]
        assert not any(T(z)) and not any(z[4:]); out.append(z[:4])
    return [sorted(out,key=lambda v:v[0])]
def taylor_shift(P,s,p):
    out=[0]; 
    for c in reversed(P): out=pmul(out,[s,1],p); out[0]=(out[0]+c)%p
    return (out+[0]*len(P))[:len(P)]
def s_A26(o):
    p,P,Q=o['p'],o['P'],o['Q']
    ss=[s for s in range(p) if taylor_shift(P,s,p)==[v%p for v in Q]]
    return [[s,peval(P,s,p),peval(P,2*s,p),peval(Q,1,p)] for s in ss]
def s_A27(o):
    p=o['p']; D=[(a-b)%p for a,b in zip(o['Q'],o['R']+[0]*len(o['Q']))]
    g=pgcd(o['F'],D,p)
    if len(g)==5: return [g]
    # otherwise: choose degree-4 subsets of common roots
    roots=[x for x in range(p) if peval(g,x,p)==0]
    out=[]
    for sub in combinations(roots,4):
        G=[1]
        for r in sub: G=pmul(G,[-r%p,1],p)
        out.append(G)
    return out
import random
def robust_lin(rows,vals,nerr,p,tries=20000,seed=1):
    """find x with rows*x==vals except at most nerr positions (random info sets)."""
    n=len(rows[0]); m=len(rows); rng=random.Random(seed); found=[]
    for _ in range(tries):
        sub=rng.sample(range(m),n)
        A=[rows[i] for i in sub]
        if len(rref(A,p)[1])<n: continue
        x=solve_lin(A,[vals[i] for i in sub],p)
        bad=[i for i in range(m) if sum(a*b for a,b in zip(rows[i],x))%p!=vals[i]%p]
        if len(bad)<=nerr:
            if x not in found: found.append(x)
            if len(found)==1: first=_
            if _>first+200: break
    return found
def s_A28(o):
    p=o['p']; A,B,C,D=o['A'],o['B'],o['C'],o['D']; n=6
    # X columns: C x_j = d_j
    X0=[[0]*n for _ in range(n)]
    for j in range(n):
        col=solve_lin(C,[D[i][j] for i in range(n)],p); assert col is not None
        for i in range(n): X0[i][j]=col[i]
    K=nullspace(C,p); r=len(K)
    if r==0: return [[v for row in X0 for v in row]]
    AX0A=matmul(matmul(A,X0,p),A,p)
    # X = X0 + sum_{a,j} W[a][j] * K[a] e_j^T ; (A K_a e_j^T A)[i][l] = (A K_a)[i] * A[j][l]
    AK=[[sum(A[i][t]*K[a][t] for t in range(n))%p for i in range(n)] for a in range(r)]
    rows=[];vals=[]
    for i in range(n):
        for l in range(n):
            rows.append([AK[a][i]*A[j][l]%p for a in range(r) for j in range(n)]); vals.append((B[i][l]-AX0A[i][l])%p)
    sols=robust_lin(rows,vals,7,p)
    out=[]
    for w in sols:
        X=[[ (X0[i][j]+sum(w[a*n+j]*K[a][i] for a in range(r)))%p for j in range(n)] for i in range(n)]
        out.append([v for row in X for v in row])
    return out
_s28=s_A28
def s_A28(o):
    out=[]
    for x in _s28(o): out+= [[x[i*6:(i+1)*6] for i in range(6)], x]
    return out
def conj_solutions(A,B,p):
    n=len(A); rows=[]
    for i in range(n):
        for j in range(n):
            r=[0]*(n*n)
            for t in range(n): r[i*n+t]+=A[t][j]; r[t*n+j]-=B[i][t]
            rows.append(r)
    return nullspace(rows,p)
def s_A29(o):
    from itertools import permutations
    p=o['p']; A,B=o['A'],o['B']; n=len(A); out=[]
    for sig in permutations(range(n)):
        if any(B[i][i]!=A[sig[i]][sig[i]] for i in range(n)): continue
        # B = S A S^-1, S[i][sig i]=w_i  =>  B[i][j] = w_i * A[sig i][sig j] / w_j
        w=[None]*n; w[0]=1; ok=True; st=[0]
        while st and ok:
            i=st.pop()
            for j in range(n):
                a=A[sig[i]][sig[j]]%p; b=B[i][j]%p
                if (a==0)!=(b==0): ok=False;break
                if a==0: continue
                wj=w[i]*a*pow(b,-1,p)%p
                if w[j] is None: w[j]=wj; st.append(j)
                elif w[j]!=wj: ok=False;break
        if ok and None not in w: out.append([list(sig),w])
    return out
def s_A30(o):
    p=o['p']; rows=o['rows']
    F,bad=bw_decode([(x,y) for x,y,_ in rows],4,p,maxe=0); assert bad==[]
    x0=rows[0][0]; out=[]
    for a in range(1,p):
        b=(o['first_relabel']-a*x0)%p
        if all(peval(F,(a*x+b)%p,p)==z%p for x,_,z in rows): out+= [[a,b,F],[a,b]+F]
    return out
def s_A31(o):
    p=o['p']; x=solve_lin(o['rows'],o['right'],p); assert x is not None and len(rref(o['rows'],p)[1])==len(x)
    return [x]
def s_A32(o):
    p=o['p']; f,bad=bw_decode(o['rows'],8,p); assert len(bad)==6
    return [[f,sorted(bad)]]
def s_A33(o):
    p=o['p']; it=o['items']; out=[]
    for sub in combinations(range(len(it)),5):
        if all(sum(pow(it[i],k,p) for i in sub)%p==o['moments'][k-1] for k in range(1,6)): out.append(list(sub))
    return out
def s_A34(o):
    p,h,y=o['p'],o['h'],o['y']; n=len(h)
    return [solve_lin([[h[(i-j)%n] for j in range(n)] for i in range(n)],y,p)]
def s_A35(o):
    p=o['p']; m=o['moments']; r=o['support_size']
    c=solve_lin([[m[k+i] for i in range(r)] for k in range(r)],[(-m[k+r])%p for k in range(r)],p)
    poly=c+[1]; xs=[x for x in range(p) if peval(poly,x,p)==0]; assert len(xs)==r
    w=solve_lin([[pow(x,k,p) for x in xs] for k in range(r)],m[:r],p)
    assert all(sum(wi*pow(x,k,p) for wi,x in zip(w,xs))%p==m[k] for k in range(len(m)))
    return [sorted([x,wi] for x,wi in zip(xs,w))]
def s_A36(o):
    p=o['p']; S=o['states']; n=len(S[0]); M=[]
    for i in range(n):
        A=[S[t] for t in range(len(S)-1)]; b=[S[t+1][i] for t in range(len(S)-1)]
        r=solve_lin(A,b,p); assert r is not None and len(rref(A,p)[1])==n; M.append(r)
    flat=[v for r in M for v in r]
    return [flat,M]
def s_A37(o):
    p=o['p']; N=14
    S=(o['S']+[0]*N)[:N]; T=(o['T']+[0]*N)[:N]
    mul=lambda a,b:(pmul(a,b,p)+[0]*N)[:N]
    z=[o['A0']]+[0]*(N-1)
    for _ in range(6):
        f=[(a-b+c)%p for a,b,c in zip(mul(z,z),mul(S,z),T)]
        fd=[(2*a-b)%p for a,b in zip(z,S)]
        d=mul(f,sinv(fd,N,p)); z=[(a-b)%p for a,b in zip(z,d)]
    A=z; B=[(s-a)%p for s,a in zip(S,A)]
    assert not any(A[6:]) and not any(B[6:]) and mul(A,B)==T
    return [[A[:6],B[:6]]]
def s_A38(o):
    p,P,Q=o['p'],o['P'],o['Q']; out=[]
    for s in range(p):
        if all(P[k]*pow(s,k,p)%p==Q[k]%p for k in range(len(P))): out.append([s,[peval(P,s*i%p,p) for i in range(1,8)]])
    return out
def s_A39(o):
    p=o['p']; v=o['values']; n=len(v)
    c=solve_lin([[pow(x,j,p) for j in range(n)] for x in range(n)],v,p)
    t=o['t']; d=[j*c[j]%p for j in range(1,n)]
    return [[peval(c,t,p),peval(d,t,p),sum(w*a for w,a in zip(o['weights'],c))%p]]
def s_A40(o):
    p=o['p']; negB=[[(-v)%p for v in r] for r in o['B']]
    x=sylvester(o['A'],negB,o['C'],p); n=len(o['B'])
    return [[x[i*n:(i+1)*n] for i in range(len(o['A']))],x]
def s_A41(o):
    p=o['p']; A=o['A']; n=len(A)
    At=[list(r) for r in zip(*A)]; D=matmul(A,At,p)
    v=solve_lin(D,o['output'],p); q=sum(v[i]*o['output'][i] for i in range(n))%p
    return [[v,q],v+[q]]
def s_A42(o):
    p=o['p']; rows=o['rows']
    F,bad=bw_decode([(x,y) for x,y,_ in rows],7,p,maxe=0); assert bad==[]
    (x0,u0),(x1,u1)=o['anchors']
    b=(u1-u0)*pow(x1-x0,-1,p)%p; a=(u0-b*x0)%p
    assert all(peval(F,(a+b*x)%p,p)==z for x,_,z in rows)
    return [[a,b,[peval(F,(a+b*q)%p,p) for q in o['query']]]]
def s_A43(o):
    p=o['p']; n=o['positions']; A=[];b=[]
    for i,j,s in o['rows']:
        r=[0]*n; r[i]+=1; r[j]+=1; A.append(r); b.append(s)
    x=solve_lin(A,b,p); assert len(rref(A,p)[1])==n
    return [x]
def s_A44(o):
    p=o['p']; R=matmul(o['A'],o['B'],p); n=len(R)
    E=[[(o['D'][i][j]-R[i][j])%p for j in range(n)] for i in range(n)]
    v=E[0][:]  # u0=1 => row0 = v
    u=[1]+[0]*(n-1)
    j=next(j for j in range(n) if v[j])
    for i in range(1,n): u[i]=E[i][j]*pow(v[j],-1,p)%p
    assert all(E[i][k]==u[i]*v[k]%p for i in range(n) for k in range(n))
    return [[u,v],u+v]
