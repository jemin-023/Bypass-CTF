import json,hashlib,base64,zlib,struct
ev=json.load(open('note17.txt'))['evidence']; card=[e['json'] for e in ev if 'json' in e][0]; G={}
for e in ev:
    if 'base64' not in e: continue
    d=base64.b64decode(e['base64']); s,p,n,c=struct.unpack('>HIHI',d[:12]); b=d[12:]; k=(p^s*41)&255; q=0; o=bytearray()
    for x in b: q=x^q^k; o.append(q)
    ok=len(b)==n and zlib.crc32(o)==c; print(e['name'],s,hex(p),n,hex(c),ok)
    if ok: G[s]=(p,c,bytes(o))
prev=0; o=b''
for s in range(len(G)): p,c,b=G[s]; assert p==prev; prev=c; o+=b
ok=prev==card['terminal_crc'] and hashlib.sha256(o).hexdigest()==card['archive_sha256']; print(ok,len(o),o[256:304])
if ok: open('a17.txt','wb').write(o[256:304])
