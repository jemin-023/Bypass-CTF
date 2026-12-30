import json,hashlib,base64
d=json.load(open('pages/page11.txt'));ev={e['name']:e for e in d['evidence']};card=ev['card.json']['json']
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in card['calibration']]
mp=[]
for j in range(8):
    cnt={}
    for a,b in cal:
        for i in range(8): cnt[(i,a[i]^b[j])]=cnt.get((i,a[i]^b[j]),0)+1
    k=max(cnt,key=cnt.get);mp.append(k);print(j,k,cnt[k])
lanes=[base64.b64decode(ev['lanes/%d.bin'%j]['base64']) for j in range(8)]
n=len(lanes[0]);out=bytearray(8*n)
for w in range(n):
    for j,(i,m) in enumerate(mp): out[8*w+i]=lanes[j][w]^m
out=bytes(out[:card['size']]);print(hashlib.sha256(out).hexdigest()==card['archive_sha256'])
print(out);a=out[256:304];print(a);open('a11.txt','wb').write(a)
