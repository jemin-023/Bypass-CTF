from lib import *;import zlib
A=load(21);o=A[0][1]['observations.json'];res=[]
def sqrt_mod(n,p):
  return [x for x in range(p) if x*x%p==n%p]
for p,s,pr,a,b,q,c in o['rows']:
  roots=[v for v in range(p) if (v*v-s*v+pr)%p==0]
  ok=[v for v in roots if (a*v*v+b*v)%p==q and (v**3+3*v+5)%p==c]
  res.append((p,roots,ok))
print(res)
from math import prod
P=prod(r[0] for r in res);x=sum(r[2][0]*(P//r[0])*pow(P//r[0],-1,r[0]) for r in res)%P
a1=str(x);print(x<2**105,sha(a1)==o['answer_sha256'])
fs=A[1][1];cd=fs['card.json'];sh=[b for n,b in fs.items() if n.endswith('.bin')];print([len(b) for b in sh])
lanes={}
for b in sh:
  for hl in(3,4):
    st=int.from_bytes(b[:2],'big');ln=int.from_bytes(b[2:hl],'big');blk=b[hl:hl+cd['block_bytes']];crc=int.from_bytes(b[hl+cd['block_bytes']:hl+cd['block_bytes']+4],'big')
    if zlib.crc32(b[:hl+cd['block_bytes']])==crc:lanes[ln]=blk;print(hl,st,ln)
miss=[l for l in range(7) if l not in lanes][0]
x=bytearray(cd['block_bytes'])
for l,blk in lanes.items():x=bytearray(a^b for a,b in zip(x,blk))
lanes[miss]=bytes(x)
data=b''.join(lanes[l] for l in range(6))[:cd['size']]
print(hashlib.sha256(data).hexdigest()==cd['archive_sha256']);a2=data[256:304].decode();print(a2)
save(21,[a1,a2])
