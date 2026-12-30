import hashlib, struct
def solve(j):
    d=j['evidence'][0]['json']; P=d['probes']
    src=[];mask=0
    for jb in range(32):
        best=max(((sum(((x>>i&1)^m)==(y>>jb&1) for x,y in P),i,m) for i in range(32) for m in (0,1)))
        src.append(best[1]); mask|=best[2]<<jb
    assert sorted(src)==list(range(32))
    def f(x): return sum(((x>>src[k])&1)<<k for k in range(32))^mask
    assert sum(f(x)!=y for x,y in P)<=9
    def finv(y):
        y^=mask; return sum(((y>>k)&1)<<src[k] for k in range(32))
    msg=b''.join(struct.pack('<I',finv(t)) for t in d['target'])
    a=msg.decode()
    assert hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256'], msg
    return a
