import hashlib
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; g=d['calibration'][0][0]
    log={}; x=1
    for e in range(p-1): log.setdefault(x,e); x=x*g%p
    E=[log[v] for _,v in d['calibration']]
    assert all(e%2 for e in E)
    s=''.join(chr(pow(t,pow(E[i%8],-1,p-1),p)) for i,t in enumerate(d['target']))
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
