import json,base64,hashlib,numpy as np
d=json.load(open('pages/page18.txt'));card=d['evidence'][0]['json'];b=base64.b64decode(d['evidence'][1]['base64'])
print(b[:20])
parts=b.split(b'\n',3);print(parts[:3])
W,H=map(int,parts[1].split());px=np.frombuffer(parts[3],np.uint8)[:W*H*3].reshape(H,W,3)
proto={c['samples'][1]:c['nibble'] for c in card['calibration']};pv=np.array(sorted(proto))
print(np.unique(px[:,:,1]),np.unique(px[:,:,2]))
nib=[]
for r in range(H):
    row=px[r,:,0].astype(int);row=np.roll(row,card['row_left_shifts'][r])
    for v in row: nib.append(proto[pv[np.argmin(abs(pv-v))]])
out=bytes((nib[2*i]<<4)|nib[2*i+1] for i in range(len(nib)//2))[:card['size']]
print(hashlib.sha256(out).hexdigest()==card['archive_sha256'])
a=out[256:304];print(a);open('/root/work/a18.txt','wb').write(a)
