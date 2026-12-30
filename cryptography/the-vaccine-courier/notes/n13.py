import hashlib, itertools
def solve(j):
    d=j['evidence'][0]['json']; C=[]
    for p,s,pr,a,b,q,cu in d['rows']:
        vs=[v for v in range(p) if (v*v-s*v+pr)%p==0 and (a*v*v+b*v)%p==q and (v**3+3*v+5)%p==cu]
        assert vs; C.append((p,vs))
    for combo in itertools.product(*[vs for _,vs in C]):
        x=0; M=1
        for (p,_),v in zip(C,combo):
            x=x+M*((v-x)*pow(M,-1,p)%p); M*=p
        if x<2**105 and hashlib.sha256(str(x).encode()).hexdigest()==d['answer_sha256']: return str(x)
    raise Exception('n13')
