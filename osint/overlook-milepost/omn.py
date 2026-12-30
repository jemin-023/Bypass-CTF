import json,ast,hashlib,hmac,struct,zlib,base64
J=json.load(open('/tmp/om/survey.json'));N=J['notebook'];salt=bytes.fromhex(N['salt'])
PG=N['pages'] if isinstance(N['pages'],list) else ast.literal_eval(N['pages'])
PG={p['number']:p for p in PG}
def dec(n,prev):
  p=PG[n];ct=base64.b64decode(p['body']);key=hashlib.sha256(prev.encode()+salt).digest()
  ks=b''.join(hmac.new(key,struct.pack('>HI',n,i),'sha256').digest() for i in range(len(ct)//32+1))
  pt=zlib.decompress(bytes(a^b for a,b in zip(ct,ks)))
  h=p.get('sha256')
  if h and hashlib.sha256(pt).hexdigest()!=h:raise ValueError('sha')
  return pt
