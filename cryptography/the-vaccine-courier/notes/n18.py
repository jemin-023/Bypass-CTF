import hashlib
def solve(j):
    d=j['evidence'][0]['json']; P=d['probes']; src=[]; mask=0
    for jb in range(8):
        sc,i,m=max((sum(((x>>i&1)^m)==(y>>jb&1) for x,y in P),i,m) for i in range(8) for m in (0,1))
        src.append(i); mask|=m<<jb
    assert sorted(src)==list(range(8))
    def inv(y):
        y^=mask; return sum(((y>>k)&1)<<src[k] for k in range(8))
    nib=[]
    for c in d['channel']:
        w=inv(c); s=0
        for pos in range(1,8):
            if w>>(pos-1)&1: s^=pos
        if s: w^=1<<(s-1)
        nib.append(((w>>2&1)<<3)|((w>>4&1)<<2)|((w>>5&1)<<1)|(w>>6&1))
    cands=[bytes(nib[k]<<4|nib[k+1] for k in range(0,len(nib),2)), bytes(nib[k+1]<<4|nib[k] for k in range(0,len(nib),2))]
    for m in cands:
        try: s=m.decode()
        except UnicodeDecodeError: continue
        if hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']: return s
    raise Exception(cands)
