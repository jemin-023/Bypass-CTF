import json,hashlib,base64,zlib
d=json.load(open('pages/page12.txt'));ev={e['name']:e['json'] for e in d['evidence']};card=ev['card.json']
m={}
for ex in card['examples']:
    s=base64.b32encode(bytes.fromhex(ex['raw'])).decode().rstrip('=')
    for a,b in zip(s,ex['encoded']):
        assert m.setdefault(b,a)==a
print(len(m))
recs={}
for r in ev['records.json']:
    if zlib.crc32(r['content'].encode())==r['crc32']: recs[r['order']]=r['content']
s=''.join(recs[k] for k in sorted(recs));s=''.join(m[c] for c in s)
s+='='*(-len(s)%8);out=base64.b32decode(s)[:card['size']]
print(hashlib.sha256(out).hexdigest()==card['archive_sha256'],len(out))
a=out[256:304];print(a);open('a12.txt','wb').write(a)
