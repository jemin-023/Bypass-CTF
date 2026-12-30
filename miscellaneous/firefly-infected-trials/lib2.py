from lib import *
B=json.loads(open(f'{H}/restored.json',encoding='utf8').read());cfg=B['configuration']
def dec2(n,prev):
    ct=bytes.fromhex(B['archive'][n-1])
    ks=hashlib.shake_256(cfg['domain'].encode()+struct.pack('>I',n)+prev).digest(len(ct))
    try:return zlib.decompress(bytes(x^y for x,y in zip(ct,ks)))
    except zlib.error:return None
def note2(n):return json.loads(open(f'{H}/B{n}.txt',encoding='utf8').read())
def show2(n):
    s=open(f'{H}/B{n}.txt',encoding='utf8').read()
    try:N=json.loads(s)
    except Exception:print(s);return
    for k,v in N.items():
        if k!='cases':print(k,':',v)
    print('cases',len(N['cases']),[len(json.dumps(c)) for c in N['cases']])
    c=N['cases'][0]
    for k,v in (c.items() if isinstance(c,dict) else [('case',c)]):
        t=json.dumps(v);print('  ',k,type(v).__name__,len(v) if hasattr(v,'__len__') else '',t[:1200])
def ans2(n,L):
    """L: list of per-case answers for layer n (n=0: raw dispatch bytes)"""
    for p in ([L] if isinstance(L,bytes) else ['\n'.join(canon(a) for a in L).encode(),'\n'.join(a if isinstance(a,str) else canon(a) for a in L).encode()]):
        r=dec2(n+1,p) if n<20 else None
        if r is not None:
            open(f'{H}/A{n}.txt','wb').write(p);open(f'{H}/B{n+1}.txt','wb').write(r);print('OK2',n,p[:300]);show2(n+1);return True
    print('WRONG2',n,canon(L)[:500] if not isinstance(L,bytes) else L);return False
def case(n,i,lim=2500):
    c=note2(n)['cases'][i]
    print('=====',n,i)
    for k,v in c.items():
        if k!='observations':print(k,':',v)
    for o in c.get('observations',[]):
        for k,v in o.items():
            t=v if isinstance(v,str) else json.dumps(v);print('  *',k,len(t),t[:lim])
            if len(t)>lim:print('   ...',t[-500:])
            if isinstance(v,dict):print('   keys',{a:(type(b).__name__,len(b) if hasattr(b,'__len__') else b) for a,b in v.items()})
def gf2(rows,n):
    """rows: ints, bit n = rhs. returns (particular, nullspace) or None"""
    piv={}
    for a in rows:
        for p,q in piv.items():
            if a>>p&1:a^=q
        c=a&((1<<n)-1)
        if not c:
            if a:return None
            continue
        p=c.bit_length()-1
        for k in piv:
            if piv[k]>>p&1:piv[k]^=a
        piv[p]=a
    x=sum((q>>n&1)<<p for p,q in piv.items())
    N=[(1<<f)|sum((q>>f&1)<<p for p,q in piv.items()) for f in range(n) if f not in piv]
    return x,N
def obs(n,i): return [o.get('json',o) for o in note2(n)['cases'][i]['observations']]
def multi(n,*C):
    """each C: list of candidate answers for that case"""
    for L in itertools.product(*C):
        for p in {'\n'.join(L).encode():0,'\n'.join(canon(a) for a in L).encode():0}:
            r=dec2(n+1,p)
            if r is not None:
                open(f'{H}/A{n}.txt','wb').write(p);open(f'{H}/B{n+1}.txt','wb').write(r);print('OK2',n,p[:300])
                try:N=json.loads(r)
                except Exception:print('FINAL',r);return True
                for i,c in enumerate(N['cases']):case(n+1,i)
                return True
    print('WRONG2',n,[c[:2] for c in C]);return False
