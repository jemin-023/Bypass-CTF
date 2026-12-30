import json,hashlib,struct
J=json.load(open('/mnt/user-data/uploads/ebeb34c0-Silver_Lake_Supply_Run.txt'))
RD={d['number']:d for d in J['remaining_dockets']}
def key(res):return hashlib.sha256(json.dumps(res,separators=(',',':'),ensure_ascii=True).encode()).digest()
def dec(n,res):
  d=RD[n];k=key(res);ct=bytes.fromhex(d['ciphertext']);nn=bytes.fromhex(d['nonce']);st=b'';i=0
  while len(st)<len(ct):st+=hashlib.blake2s(nn+struct.pack('>I',i),key=k,digest_size=32).digest();i+=1
  pt=bytes(a^b for a,b in zip(ct,st))
  return pt if hashlib.sha256(pt).hexdigest()==d['digest'] else None
