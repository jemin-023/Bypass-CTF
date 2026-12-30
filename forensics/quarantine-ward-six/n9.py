import json,zlib
D=json.load(open('note9.txt'))['evidence'][0]['json']; W=D['weights']; T=sum(W)
n=int(D['tag_hex'],16); d=1<<D['denominator_power']; o=''   # tag = n/d inside [0,1), exact integers
for _ in range(D['length']):
    x=n*T; c=0
    for ch,w in zip(D['alphabet'],W):
        if x<(c+w)*d: break
        c+=w
    o+=ch; n=x-c*d; d*=w
ok=zlib.crc32(o.encode())==D['crc32']; print(ok,o)
if ok: open('a9.txt','w').write(o)
