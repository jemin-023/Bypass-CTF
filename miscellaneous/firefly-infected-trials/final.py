from lib import *
t=open(f'{H}/note34.txt','rb').read();A=J['sealed_archive'];print(A.keys());d=A['descriptor']
b=base64.b64decode([v for k,v in A.items() if k!='descriptor'][0])
k=hashlib.sha256(t).digest();ks=bytearray();c=0
while len(ks)<len(b):ks+=hmac.new(k,bytes.fromhex(d['nonce'])+struct.pack('>I',c),hashlib.sha256).digest();c+=1
p=zlib.decompress(bytes(x^y for x,y in zip(b,ks)))
print(len(p)==d['bytes'],hashlib.sha256(p).hexdigest()==d['sha256'])
open(f'{H}/restored.json','wb').write(p);print(p[:3000])
