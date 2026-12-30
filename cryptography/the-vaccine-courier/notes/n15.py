import hashlib
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; c=d['coefficients']; assert c[-1]==1
    roots=[]
    for x in range(p):
        r=0
        for a in reversed(c): r=(r*x+a)%p
        if r==0: roots.append(x)
    assert len(roots)==len(c)-1
    s=','.join(map(str,roots))
    assert hashlib.sha256(s.encode()).hexdigest()==d['answer_sha256']
    return s
