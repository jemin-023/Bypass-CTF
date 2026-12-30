import zlib
def solve(j):
    d=j['evidence'][0]['json']; li=j['evidence'][1]['json']
    lo,hi=d['minimum_lexeme_length'],d['maximum_lexeme_length']; syms=d['symbols']
    dom={s:None for s in syms}
    ex=[(e['gloss'],e['encoded']) for e in d['examples']]
    for g,e in ex:
        for pos in range(len(g)):
            # all substrings possible for that position
            cands=set()
            for i in range(0,len(e)):
                for L in range(lo,hi+1):
                    cands.add(e[i:i+L])
            if pos==0: cands={e[:L] for L in range(lo,hi+1)}
            if pos==len(g)-1: cands={e[-L:] for L in range(lo,hi+1)}
            s=g[pos]; dom[s]=cands if dom[s] is None else dom[s]&cands
    changed=True
    while changed:
        changed=False
        for g,e in ex:
            ok={i:set() for i in range(len(g))}
            def rec(i,off,ch):
                if i==len(g):
                    if off==len(e):
                        for k,c in enumerate(ch): ok[k].add(c)
                    return
                for c in dom[g[i]]:
                    if e.startswith(c,off): rec(i+1,off+len(c),ch+[c])
            rec(0,0,[])
            for i,s in enumerate(g):
                # a symbol can repeat in a gloss; intersect per occurrence
                nd=dom[s]&ok[i]
                if nd!=dom[s]: dom[s]=nd; changed=True
    assert all(len(v)==1 for v in dom.values()), {k:v for k,v in dom.items() if len(v)!=1}
    lex={s:next(iter(v)) for s,v in dom.items()}
    assert len(set(lex.values()))==len(lex)
    inv={v:k for k,v in lex.items()}; out=''; cur=''
    for ch in li['encoded']:
        cur+=ch
        if cur in inv: out+=inv[cur]; cur=''
    assert cur=='' and len(out)==li['symbol_count'] and zlib.crc32(out.encode())==li['crc32']
    return out+'|'+','.join(lex[s] for s in syms)
