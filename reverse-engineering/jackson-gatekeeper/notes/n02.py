import hashlib, zlib, sys
def solve(j):
    c=j['evidence'][0]['json']; rec=j['evidence'][1]['json']
    S=c['states']; X=c['input_symbols']; tr=c['traces']
    out={}
    for t in tr:
        k=(t['start'],t['inputs'][0]); v=t['outputs'][0]
        assert out.setdefault(k,v)==v
    assert len(out)==len(S)*len(X)
    nxt={}
    sys.setrecursionlimit(10000)
    # check function: positions other than index 1 must match; end must match
    def check(t):
        s=t['start']
        for i,x in enumerate(t['inputs']):
            if i>=1 and i!=1 and out[(s,x)]!=t['outputs'][i]: return False
            if (s,x) not in nxt: return None
            s=nxt[(s,x)]
        return s==t['end']
    def need(t):
        s=t['start']
        for x in t['inputs']:
            if (s,x) not in nxt: return (s,x)
            s=nxt[(s,x)]
    sols=[]
    def dfs():
        for t in tr:
            r=check(t)
            if r is False: return
        unk=None
        for t in tr:
            if check(t) is None: unk=need(t); break
        if unk is None:
            sols.append(dict(nxt)); return
        for s2 in S:
            nxt[unk]=s2; dfs(); del nxt[unk]
            if len(sols)>1: return
    dfs()
    assert len(sols)==1, len(sols)
    nxt=sols[0]
    assert len(nxt)==len(S)*len(X)
    s=rec['initial']; inp=''
    for b in rec['encoded']:
        xs=[x for x in X if out[(s,x)]==b]; assert len(xs)==1
        inp+=xs[0]; s=nxt[(s,xs[0])]
    assert s==rec['terminal']
    assert zlib.crc32(inp.encode())==rec['crc32']
    tbl='\n'.join(f'{q},{x},{out[(q,x)]},{nxt[(q,x)]}' for q in S for x in X)
    return inp+'|'+hashlib.sha256(tbl.encode()).hexdigest()
