import json,zlib
E={e['name']:e['json'] for e in json.load(open('note4.txt'))['evidence']}
X=E['compound-lexicon.json']; L=E['long-inscription.json']; S=X['symbols']; ex=[(e['gloss'],e['encoded']) for e in X['examples']]
def splits(g,s):
    for a in(2,3,4):
        for b in(2,3,4):
            c=len(s)-a-b
            if 2<=c<=4:
                m={}
                if all(m.setdefault(k,v)==v for k,v in zip(g,(s[:a],s[a:a+b],s[a+b:]))): yield m
pf=lambda x,y:x.startswith(y) or y.startswith(x)
sols=[]
def comp(m,D): return all((D[k]==v) if k in D else not any(pf(v,w) for w in D.values()) for k,v in m.items()) and not any(pf(m[a],m[b]) for a in m for b in m if a<b)
def go(D,rem):
    if len(sols)>3: return
    rem2=[]
    for o in rem:
        o=[m for m in o if comp(m,D)]
        if not o: return
        if any(any(k not in D for k in m) for m in o): rem2.append(o)
    if not rem2: sols.append(D); return
    rem2.sort(key=len)
    for m in rem2[0]: go({**D,**m},rem2[1:])
go({},[list(splits(*e)) for e in ex]); print('solutions',len(sols))
for D in sols:
    assert len(D)==len(S); inv={v:k for k,v in D.items()}; s=L['encoded']; o='';i=0
    while i<len(s):
        for n in(2,3,4):
            if s[i:i+n] in inv: o+=inv[s[i:i+n]]; i+=n; break
        else: print('stuck',i); break
    ok=len(o)==L['symbol_count'] and zlib.crc32(o.encode())==L['crc32']; print(ok,o,D)
    if ok: open('a4.txt','w').write(o+'|'+','.join(D[c] for c in S))
