import json, hashlib, hmac, base64, zlib, struct, random
def load(path):
    d=open(path,'rb').read(); assert d[:4]==b'VAC4'
    n=int.from_bytes(d[4:8],'little'); assert len(d)==8+n
    return json.loads(d[8:8+n])
def open_note(nb,n,prev):
    page=nb['pages'][n-1]; assert page['number']==n
    key=hashlib.sha256(prev.encode()+bytes.fromhex(nb['salt'])).digest()
    body=base64.b64decode(page['body']); ks=b''; c=0
    while len(ks)<len(body):
        ks+=hmac.new(key,struct.pack('>HI',n,c),hashlib.sha256).digest(); c+=1
    try: pt=zlib.decompress(bytes(a^b for a,b in zip(body,ks)))
    except Exception: return None
    return pt if hashlib.sha256(pt).hexdigest()==page['sha256'] else None
par=lambda x: bin(x).count('1')&1
def hamming8(m):
    d=[(m>>i)&1 for i in range(4)]; w=[0]*9
    w[3],w[5],w[6],w[7]=d
    w[1]=w[3]^w[5]^w[7]; w[2]=w[3]^w[6]^w[7]; w[4]=w[5]^w[6]^w[7]
    w[8]=sum(w[1:8])&1
    return sum(w[p]<<(p-1) for p in range(1,9))
def nearest(words,enc,K,maxe):
    out=[]
    for w in words:
        best=sorted((bin(enc(m)^w).count('1'),m) for m in range(1<<K))
        assert best[0][0]<=maxe and best[1][0]>best[0][0], best[:2]
        out.append(best[0][1])
    return out
def token(o):
    R=o['records']; bits=''
    for r in R[:3]:
        if r['mode']=='extended parity': enc=hamming8
        elif r['mode']=='affine Boolean code':
            enc=lambda m:sum((par((m&31)&x)^(m>>5&1))<<x for x in range(32))
        elif r['mode']=='binary field basis':
            B=r['basis']; enc=lambda m:__import__('functools').reduce(lambda a,i:a^(B[i] if m>>i&1 else 0),range(len(B)),0)
        ms=nearest(r['words'],enc,r['message_bits'],r['maximum_errors'])
        s=''.join(format(m,f"0{r['message_bits']}b") for m in ms)
        if r['padding_bits']: s=s[:-r['padding_bits']]
        bits+=s
    assert len(bits)%8==0
    out=int(bits,2).to_bytes(len(bits)//8,'big')
    # convolutional: Viterbi with lexicographic tie-break
    c=R[3]; y=c['bits']; T=len(y)//2
    paths={0:(0,'')}
    for t in range(T):
        nxt={}
        for s,(dist,p) in paths.items():
            for u in (0,1):
                z=(s<<1)|u; o1=(par(z&7),par(z&5)); ns=z&3
                cand=(dist+(o1[0]!=y[2*t])+(o1[1]!=y[2*t+1]),p+str(u))
                if ns not in nxt or cand<nxt[ns]: nxt[ns]=cand
        paths=nxt
    dist,p=paths[0]; assert p.endswith('00')
    p=p[:-2]; assert len(p)%8==0
    out+=int(p,2).to_bytes(len(p)//8,'big')
    # Reed-Solomon style: robust interpolation over F_p
    q=R[4]; P=q['p']; rows=q['rows']; k=q['degree_bound']+1
    rng=random.Random(1); sol=set()
    def interp(pts):
        coef=[0]*k
        for i,(xi,yi) in enumerate(pts):
            num=[1]; den=1
            for jj,(xj,_) in enumerate(pts):
                if jj==i: continue
                num=[(a-xj*b)%P for a,b in zip([0]+num,num+[0])]; den=den*(xi-xj)%P
            f=yi*pow(den,-1,P)%P
            coef=[(a+f*b)%P for a,b in zip(coef,num)]
        return coef
    for it in range(400):
        c2=interp(rng.sample(rows,k))
        bad=sum(sum(cf*pow(x,e,P) for e,cf in enumerate(c2))%P!=v for x,v in rows)
        if bad<=q['errors']: sol.add(tuple(c2))
    assert len(sol)==1, sol
    cf=sol.pop(); assert max(cf)<256
    out+=bytes(cf)
    return out.hex(), dist
