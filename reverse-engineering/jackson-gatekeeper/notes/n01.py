import itertools
NAMES=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def ap(op,r,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]+b)&255
    elif op=='ROL': k=b%8; r[a]=((r[a]<<k)|(r[a]>>(8-k)))&255
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]+r[b])&255
    elif op=='MUL': r[a]=(r[a]*(b|1))&255
    elif op=='XORMIX': r[a]^=r[b]
def inv(op,r,a,b):
    if op=='XOR': r[a]^=b
    elif op=='ADD': r[a]=(r[a]-b)&255
    elif op=='ROL': k=b%8; r[a]=((r[a]>>k)|(r[a]<<(8-k)))&255
    elif op=='SWAP': r[a],r[b]=r[b],r[a]
    elif op=='MIX': r[a]=(r[a]-r[b])&255
    elif op=='MUL': r[a]=(r[a]*pow(b|1,-1,256))&255
    elif op=='XORMIX': r[a]^=r[b]
def solve(j):
    cal=j['evidence'][0]['json']; prog=j['evidence'][1]['json']
    mp,ex,r=vmsolve(cal['compound_traces'],cal['registers'],prog['instructions'],prog['exported_terminal'])
    return r.hex()+'|'+','.join(map(str,ex))+'|'+','.join(f'{k}:{mp[k]}' for k in sorted(mp))
def vmsolve(tr,R,pinstr,pterm):
    opcs=sorted({i[0] for t in tr for i in t['instructions']}|{i[0] for i in pinstr})
    assert len(opcs)==7
    sols=[]
    for perm in itertools.permutations(NAMES):
        mp=dict(zip(opcs,perm))
        cand=[set(range(R)) for _ in range(R)]
        ok=True
        for t in tr:
            r=list(bytes.fromhex(t['before']))
            for o,a,b in t['instructions']: ap(mp[o],r,a,b)
            e=bytes.fromhex(t['exported_after'])
            for s in range(R):
                cand[s]&={c for c in range(R) if r[c]==e[s]}
                if not cand[s]: ok=False;break
            if not ok: break
        if ok and all(len(c)==1 for c in cand):
            sols.append((mp,[next(iter(c)) for c in cand]))
    assert len(sols)==1, len(sols)
    mp,ex=sols[0]
    e=bytes.fromhex(pterm)
    r=[0]*R
    for s in range(R): r[ex[s]]=e[s]
    for o,a,b in reversed(pinstr): inv(mp[o],r,a,b)
    return mp,ex,bytes(r)
