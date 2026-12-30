import sys;sys.path.insert(0,'/tmp/s')
from g import *
from g import summ
import base64,hmac,heapq,glob
J=json.load(open('/mnt/user-data/uploads/1b35cc69-The_Reservoir_Crossing.txt'));NB=J['notebook']
def nop(n,prev):
  pg=NB['pages'][n-1];b=base64.b64decode(pg['body']);k=hashlib.sha256(prev.encode()+bytes.fromhex(NB['salt'])).digest();s=b'';c=0
  while len(s)<len(b):s+=hmac.new(k,struct.pack('>HI',n,c),hashlib.sha256).digest();c+=1
  p=zlib.decompress(bytes(x^y for x,y in zip(b,s)));assert hashlib.sha256(p).hexdigest()==pg['sha256'];return p
def nshow(n):
  p=open(f'/tmp/n/{n}','rb').read()
  try:x=json.loads(p)
  except Exception:print(n,p[:3000]);return
  for a,b in x.items():print('  ',a,':',b if isinstance(b,str) and len(b)<2500 else summ(b))
def nsave(n,ans):
  """ans of page n (0=token)"""
  try:p=nop(n+1,ans)
  except zlib.error:print('FAILED',n,ans[:100]);return False
  open(f'/tmp/n/{n+1}','wb').write(p);open(f'/tmp/n/a{n}','w').write(ans);print('OPENED',n+1);nshow(n+1);return True
def NL(n):return json.load(open(f'/tmp/n/{n}'))
