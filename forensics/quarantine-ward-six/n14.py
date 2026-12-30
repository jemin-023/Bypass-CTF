import json,hashlib,base64,zlib
ev=json.load(open('note14.txt'))['evidence']; card=ev[0]['json']; S={}
for e in ev[1:]:
    d=base64.b64decode(e['base64']); ok=zlib.crc32(d[:-4])==int.from_bytes(d[-4:],'big'); print(d[:3].hex(),len(d),ok)
    if ok: S[int.from_bytes(d[:2],'big'),d[2]]=d[3:-4]
o=b''
for s in range(card['stripes']):
    L=[S.get((s,i)) for i in range(7)]; assert L.count(None)==1
    x=bytes(192)
    for b in L:
        if b: x=bytes(p^q for p,q in zip(x,b))
    o+=b''.join(b if b is not None else x for b in L[:6])
o=o[:card['size']]; ok=hashlib.sha256(o).hexdigest()==card['archive_sha256']; print(ok,o[256:304])
if ok: open('a14.txt','wb').write(o[256:304])
