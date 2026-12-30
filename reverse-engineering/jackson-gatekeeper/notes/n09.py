import hashlib
def solve(j):
    d=j['evidence'][0]['json']; T={}
    for s,i,o,n in d['probes']: T[(s,o)]=(i,n)
    s=0; out=''
    for o in d['target']:
        i,s=T[(s,o)]; out+=str(i)
    assert hashlib.sha256(out.encode()).hexdigest()==d['answer_sha256']
    return out
