import sys,json,hashlib,hmac,base64,zlib,struct,os
cfg=json.load(open(sys.argv[1]));nb=cfg['notebook'];salt=bytes.fromhex(nb['salt'])
prev=open(sys.argv[2]).read().strip()
answers=json.load(open(sys.argv[3]))
out=sys.argv[4]
for p in nb['pages']:
    n=p['number'];body=base64.b64decode(p['body'])
    key=hashlib.sha256(prev.encode()+salt).digest()
    ks=b'';c=0
    while len(ks)<len(body):
        ks+=hmac.new(key,struct.pack('>HI',n,c),hashlib.sha256).digest();c+=1
    raw=bytes(a^b for a,b in zip(body,ks))
    try: pt=zlib.decompress(raw)
    except Exception as e:
        print('page',n,'fail',e);break
    ok=hashlib.sha256(pt).hexdigest()==p['sha256']
    print('page',n,ok,len(pt))
    if not ok: break
    open(os.path.join(out,'page%02d.txt'%n),'wb').write(pt)
    if str(n) not in answers: break
    prev=answers[str(n)]
