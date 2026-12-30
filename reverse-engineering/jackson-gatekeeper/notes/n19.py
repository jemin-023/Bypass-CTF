def cky(d,leaf):
    T=d['terminals']; n=len(T); S=d['symbols']
    best={}
    for i,t in enumerate(T):
        for a in S: best[(i,i+1,a)]=(d['leaf_costs'][a][t],leaf(a,i,t))
    for L in range(2,n+1):
        for i in range(n-L+1):
            k=i+L
            for p,l,r,c in d['rules']:
                for m in range(i+1,k):
                    cl,sl=best[(i,m,l)]; cr,sr=best[(m,k,r)]
                    cand=(c+cl+cr,f'{p}({sl},{sr})')
                    if (i,k,p) not in best or cand<best[(i,k,p)]: best[(i,k,p)]=cand
    c,s=best[(0,n,d['root'])]
    return f'{c}|{s}'
def solve(j):
    d=j['evidence'][0]['json']
    leaves=[lambda a,i,t:f'{a}({t})', lambda a,i,t:f'{a}(0)', lambda a,i,t:f'{a}({i})', lambda a,i,t:a]
    return sorted({cky(d,f) for f in leaves})
