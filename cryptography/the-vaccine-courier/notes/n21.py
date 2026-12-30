import hashlib
from collections import defaultdict
from notes.poly import interp, ev
def solve(j):
    d=j['evidence'][0]['json']; p=d['p']; X=dict((l,x) for l,x in d['lane_calibration'])
    S=defaultdict(list)
    for s,l,v in d['packets']: S[s].append((X[l],v))
    out=b''
    for s in sorted(S):
        pts=S[s]; c=interp(pts[:6],p)
        assert all(ev(c,x,p)==v for x,v in pts)
        assert max(c)<256; out+=bytes(c)
    r=out.decode()
    cands=[r, bytes(b for s in sorted(S) for b in reversed(out[6*s:6*s+6])).decode()]
    for a in cands:
        if hashlib.sha256(a.encode()).hexdigest()==d['answer_sha256']: return a
    raise Exception(cands)
