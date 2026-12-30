import sys,json,base64,hashlib
d=json.load(open(sys.argv[1])); px=base64.b64decode(d['rgb']); W=d['width']
print({k:v for k,v in d.items() if k not in('rgb','fiducials')},len(px),len(d['fiducials']))
for order in ('xy','yx'):
    bits=''
    for a,b in d['fiducials']:
        x,y=(a,b) if order=='xy' else (b,a)
        i=(y*W+x)*3; bits+=str((px[i]^px[i+1]^px[i+2])&1)
    s=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
    ok=hashlib.sha256(s).hexdigest()==d.get('answer_sha256')
    print(order,ok,s)
    if ok: open('/root/w/a16.txt','wb').write(s)
