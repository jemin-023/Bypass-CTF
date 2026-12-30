import json,hashlib,base64
E={e['name']:e for e in json.load(open('note18.txt'))['evidence']}; card=E['card.json']['json']; d=base64.b64decode(E['capture.bin']['base64']); K=card['calibration']
r=sorted(((sum((a*x+b)&255==y for x,y in K),a,b) for a in range(1,256,2) for b in range(256)),reverse=True); print(r[:3],len(K))
_,a,b=r[0]; ai=pow(a,-1,256); p=card['initial_feedback']; o=bytearray()
for y in d: o.append(((y-b)*ai&255)^p); p=y
o=bytes(o[:card['size']]); ok=hashlib.sha256(o).hexdigest()==card['archive_sha256']; print(ok,o[256:304])
if ok: open('a18.txt','wb').write(o[256:304])
