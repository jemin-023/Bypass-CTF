import sys;sys.path.insert(0,'/root')
from lib import *
import zlib,glob
from collections import defaultdict,Counter
o=load(14,0,'compound-lexicon.json');print({k:v for k,v in o.items() if k!='examples'},len(o['examples']))
dom={}
while 1:
    ch=False
    for e in o['examples']:
        g=e['gloss'];s=e['encoded'];ok=[set(),set(),set()]
        for a in(2,3,4):
            for b in(2,3,4):
                if 2<=len(s)-a-b<=4:
                    t=(s[:a],s[a:a+b],s[a+b:])
                    if all(c not in dom or x in dom[c] for c,x in zip(g,t)) and all(g[i]!=g[j] or t[i]==t[j] for i in range(3) for j in range(i)):
                        for q,x in zip(ok,t): q.add(x)
        for c,q in zip(g,ok):
            n=dom[c]&q if c in dom else q
            if n!=dom.get(c): dom[c]=n;ch=True
    if not ch: break
print({c:v for c,v in dom.items() if len(v)!=1},len(dom))
k=[k for k in o if 'symbol' in k or 'alphabet' in k];sy=o[k[0]] if k else ''.join(sorted(dom))
l=load(14,0,'long-inscription.json');m={next(iter(v)):c for c,v in dom.items()};s=l['encoded'];out='';i=0
while i<len(s):
    for n in(2,3,4):
        if s[i:i+n] in m: out+=m[s[i:i+n]];i+=n;break
    else: raise SystemExit('fail')
print(out,len(out)==l['symbol_count'],zlib.crc32(out.encode())==l['crc32'])
r=out+'|'+','.join(next(iter(dom[c])) for c in sy);print(r)
c=load(14,1,'card.json');bl={}
for f in glob.glob(B+'pages/14/rec1_shards_*'):
    d=open(f,'rb').read();q=int.from_bytes(d[:2],'big')
    print(d[2],zlib.crc32(d[:-4])==int.from_bytes(d[-4:],'big'));bl[q,d[2]]=d[3:-4]
out=b''
for q in range(c['stripes']):
    for j in range(6):
        if (q,j) not in bl:
            x=0
            for t in range(7):
                if t!=j: x^=int.from_bytes(bl[q,t],'big')
            bl[q,j]=x.to_bytes(192,'big')
        out+=bl[q,j]
out=out[:c['size']];print(hashlib.sha256(out).hexdigest()==c['archive_sha256']);trysave(14,[r,out[256:304].decode()])
