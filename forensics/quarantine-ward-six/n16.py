import json,hashlib,base64
from collections import Counter
ev=json.load(open('note16.txt'))['evidence']; card=ev[0]['json']; W=card['width']
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in card['calibration']]
lanes=[base64.b64decode(e['base64']) for e in ev[1:]]; inv={}
for o in range(W):
    n,src,m=max((Counter(b[o]^a[p] for a,b in cal).most_common(1)[0][::-1]+(p,))[0:1]+(p,Counter(b[o]^a[p] for a,b in cal).most_common(1)[0][0]) for p in range(W))
    print('col',o,'from',src,'mask',m,'votes',n,'/',len(cal)); inv[src]=(o,m)
assert len(inv)==W
o=bytes(lanes[inv[p][0]][i]^inv[p][1] for i in range(len(lanes[0])) for p in range(W))
assert not any(o[card['size']:]); o=o[:card['size']]; ok=hashlib.sha256(o).hexdigest()==card['archive_sha256']; print(ok,o[256:304])
if ok: open('a16.txt','wb').write(o[256:304])
