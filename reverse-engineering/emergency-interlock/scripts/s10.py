import json,zlib,itertools
g=json.load(open('note10.json'))['evidence'][0]['json'];n=g['width']**2
rows=[(1<<int(k))|(v<<n) for k,v in g['known'].items()]
for p in g['parities']:
    r=p['parity']<<n
    for c in p['cells']:r^=1<<c
    rows.append(r)
piv={}
for r in rows:
    for c in range(n):
        if r>>c&1:
            if c in piv:r^=piv[c]
            else:piv[c]=r;break
    else:assert r==0,'inconsistent'
free=[c for c in range(n) if c not in piv];print('free',len(free));assert len(free)<=18
for f in itertools.product((0,1),repeat=len(free)):
    x=dict(zip(free,f))
    for c in range(n-1,-1,-1):
        if c in piv:
            r=piv[c];v=r>>n&1
            for d in range(c+1,n):
                if r>>d&1:v^=x[d]
            x[c]=v
    s=''.join(str(x[c]) for c in range(n))
    if zlib.crc32(s.encode())==g['checksum']:print('crc ok');open('a10.txt','w').write(s);break
