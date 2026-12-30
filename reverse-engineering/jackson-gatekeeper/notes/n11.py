import hashlib
def solve(j):
    d=j['evidence'][0]['json']; r=[int(x) for x in d['terminal']]
    for i,k,c in reversed(d['operations']):
        assert i!=k; r[i]-=c*r[k]**2
    a=','.join(map(str,r))
    assert hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256']
    return a
