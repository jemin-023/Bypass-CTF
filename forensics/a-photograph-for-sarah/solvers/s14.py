import sys,json,hashlib,numpy as np
D=sys.argv[1]; c=json.load(open(D+'/card.json'))
d=open(D+'/film.ppm','rb').read(); parts=d.split(b'\n',3); w,h=map(int,parts[1].split()); px=np.frombuffer(parts[3],np.uint8).reshape(h,w,3)
proto={cal['nibble']:cal['samples'][1] for cal in c['calibration']}
inv=lambda v:min(proto,key=lambda k:abs(proto[k]-int(v)))
for sgn in (1,-1):
    nib=[]
    for r in range(h):
        row=np.roll(px[r,:,0],sgn*c['row_left_shifts'][r]); nib+=[inv(v) for v in row]
    data=bytes(nib[i]*16+nib[i+1] for i in range(0,len(nib),2))[:c['size']]
    print(sgn,hashlib.sha256(data).hexdigest()==c['archive_sha256'],data[:40])
    if hashlib.sha256(data).hexdigest()==c['archive_sha256']:
        open(D+'/archive.bin','wb').write(data); print(data[256:304]); open('/root/w/a14.txt','wb').write(data[256:304])
