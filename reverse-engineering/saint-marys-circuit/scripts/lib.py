import json,random,hashlib,itertools,sys,zlib,math
from collections import Counter,defaultdict
def solve(rows,n):
    piv={}
    for a,y in rows:
        for c,(pa,py) in piv.items():
            if a>>c&1:a^=pa;y^=py
        if a==0:
            if y:return None
            continue
        c=a.bit_length()-1
        for k,(pa,py) in list(piv.items()):
            if pa>>c&1:piv[k]=(pa^a,py^y)
        piv[c]=(a,y)
    return sum(piv[c][1]<<c for c in piv) if len(piv)==n else None
par=lambda x:x.bit_count()&1
def affine(T,w,maxe,extra=3):
    """robust affine fit; returns list of (mask|const<<w)"""
    M=[]
    for b in range(w):
        R=[(x|1<<w,y>>b&1) for x,y in T]
        while 1:
            s=solve(random.sample(R,w+extra),w+1)
            if s is None: continue
            if sum(par(s&a)!=y for a,y in R)<=maxe: break
        M.append(s)
    return M
def affinv(M,w,c): return solve([(M[b]&((1<<w)-1),(c>>b&1)^(M[b]>>w)) for b in range(w)],w)
def load(O,n,i): return json.load(open(f'{O}/r{n}_{i}_DATA'))
def chk(s,J): h=hashlib.sha256(s.encode()).hexdigest()==J['answer_sha256'];print(repr(s)[:300],h);return h
def save(O,n,*a): open(f'{O}/a{n}','w').write('\n'.join(a))
def solvep(A,Y,p):
    """solve A X = Y mod p (Y matrix rows). returns X or None"""
    n=len(A[0]);R=[list(a)+list(y) for a,y in zip(A,Y)];r=0
    for c in range(n):
        q=next((i for i in range(r,len(R)) if R[i][c]%p),None)
        if q is None:return None
        R[r],R[q]=R[q],R[r];iv=pow(R[r][c],-1,p);R[r]=[x*iv%p for x in R[r]]
        for i in range(len(R)):
            if i!=r and R[i][c]:
                f=R[i][c];R[i]=[(x-f*y)%p for x,y in zip(R[i],R[r])]
        r+=1
    if any(any(x%p for x in row[n:]) for row in R[r:]):return None
    return [row[n:] for row in R[:n]]
def tryopen(O,n,*cands):
    """cands: list of candidate lists per answer; saves combo that opens record n+1"""
    sys.argv=['x',O]
    from rec import openrec
    for c in itertools.product(*cands):
        try: openrec(n+1,'\n'.join(c).encode())
        except Exception: continue
        save(O,n,*c);print('OPENED',c);return c
    print('NO CANDIDATE OPENED')
