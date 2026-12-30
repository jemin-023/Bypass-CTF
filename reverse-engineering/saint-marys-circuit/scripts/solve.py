import sys,json,re,base64,hashlib,hmac,zlib
from collections import defaultdict
raw=open(sys.argv[1]).read()
cfg=json.loads(re.search(r'CONFIG9 (\{.*?\}) \$end',raw,re.S).group(1))
sealed=re.search(r'comment SEALED9 (.*?)\$end',raw,re.S).group(1)
ct=base64.b64decode(''.join(sealed.split()))
body=raw[raw.index('$enddefinitions'):]
body=re.sub(r'\$comment.*?\$end','',body,flags=re.S).replace('$enddefinitions $end','')
st={c:None for c in '!"#$%&'}; steps=[]; 
for l in body.split('\n'):
    l=l.strip()
    if not l or l.startswith('$'): continue
    if l[0]=='#':
        steps.append(dict(st))   # state after previous timestep
    elif l[0]=='b':
        v,i=l[1:].split(); st[i]=int(v,2) if set(v)<=set('01') else None
    else: st[l[1:]]=int(l[0]) if l[0] in '01' else None
steps.append(dict(st))
edge={m['module']:m['active_edge'] for m in cfg['modules']}
cal=defaultdict(list);dat=defaultdict(list)
for a,b in zip(steps,steps[1:]):
    if a['!'] is None or a['!']==b['!']: continue
    e='rising' if b['!'] else 'falling'
    if b['"']!=1 or edge.get(b['$'])!=e: continue
    (cal if b['#'] else dat)[b['$']].append((b['%'],b['&']))
tok=b''
for m in cfg['modules']:
    k=m['module'];T=m['training_words'];C=[x[1] for x in cal[k]]
    assert len(C)==len(T),(k,len(C),len(T))
    mask=C[T.index(0)]
    perm=[]
    for b in range(12):
        d=C[T.index(1<<b)]^mask; assert bin(d).count('1')==1,(k,b); perm.append(d.bit_length()-1)
    wire=lambda w:sum(((w>>b)&1)<<perm[b] for b in range(12))^mask
    assert all(wire(t)==c for t,c in zip(T,C)),k
    out={};fix=0
    for g,w in dat[k]:
        w^=mask; u=sum(((w>>perm[b])&1)<<b for b in range(12))
        s=0
        for p in range(1,13):
            if u>>(p-1)&1: s^=p
        if s: assert s<=12; u^=1<<(s-1);fix+=1
        by=sum(((u>>(p-1))&1)<<i for i,p in enumerate([3,5,6,7,9,10,11,12]))
        n=g; 
        for sh in(1,2,4): n^=n>>sh
        out.setdefault((n-m['start_sequence'])%256,set()).add(by)
    print(k,len(dat[k]),sorted(out),'fixed',fix,file=sys.stderr)
    assert sorted(out)==list(range(m['data_count'])) and all(len(v)==1 for v in out.values()),(k,out)
    prev=0;o=[]
    for i in range(m['data_count']): prev^=min(out[i]); o.append(prev)
    tok+=bytes(o)
token=tok.hex(); print('token',token,tok)
A=cfg['archive'];key=hashlib.sha256(token.encode()).digest();n=bytes.fromhex(A['nonce'])
ks=b''.join(hmac.new(key,n+i.to_bytes(4,'big'),hashlib.sha256).digest() for i in range(len(ct)//32+1))
d=zlib.decompressobj(); pt=d.decompress(bytes(x^y for x,y in zip(ct,ks)),A['bytes']+1)
print(len(pt),A['bytes'],hashlib.sha256(pt).hexdigest()==A['sha256'])
open(sys.argv[2],'wb').write(pt)
