import json,hashlib,base64,zlib,re
D=json.load(open('note19.txt'))['evidence'][0]['json']; I=base64.b64decode(D['image']); G={}; tot=0
for m in re.finditer(b'(?=\x9d\x53\x52)',I):
    s=m.start()+3; tot+=1
    if s+23>len(I): continue
    n=I[s+22]; e=s+23+n; dg=I[e:e+16]
    if len(I)<e+20: continue
    c=zlib.crc32(I[s:e+16])==int.from_bytes(I[e+16:e+20],'big'); h=hashlib.sha256(I[s:e]).digest()[:16]==dg
    if c and h: G[dg]=(int.from_bytes(I[s:s+2],'big'),I[s+6:s+22],I[s+23:e])
print('markers',tot,'valid',len(G)); t=bytes.fromhex(D['terminal']); o=[]
while any(t): r=G[t]; o.append(r); t=r[1]
o.reverse(); print([r[0] for r in o]); A=b''.join(r[2] for r in o).decode(); ok=hashlib.sha256(A.encode()).hexdigest()==D['answer_sha256']; print(ok,A)
if ok: open('a19.txt','w').write(A)
