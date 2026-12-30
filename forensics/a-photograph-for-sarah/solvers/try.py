# try.py cfg page_n prevfile candfile(one candidate per line) -> prints matching
import sys,json,hashlib,hmac,base64,zlib,struct
cfg=json.load(open(sys.argv[1]));nb=cfg['notebook'];salt=bytes.fromhex(nb['salt'])
n=int(sys.argv[2]); p=[q for q in nb['pages'] if q['number']==n][0]; body=base64.b64decode(p['body'])[:64]
for cand in open(sys.argv[3]).read().split('\n'):
    if not cand: continue
    key=hashlib.sha256(cand.encode()+salt).digest()
    ks=hmac.new(key,struct.pack('>HI',n,0),hashlib.sha256).digest()+hmac.new(key,struct.pack('>HI',n,1),hashlib.sha256).digest()
    raw=bytes(a^b for a,b in zip(body,ks))
    try:
        zlib.decompressobj().decompress(raw); print('OK',cand); break
    except Exception: pass
else: print('none')
