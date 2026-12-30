from g import *
o=L(1);j=o[0][0]['json'];print({k:v for k,v in j.items() if k not in('known','parities')})
kn={int(k):v for k,v in j['known'].items()};N=169
rows=[]
for p in j['parities']:
  m=0;r=p['parity']
  for c in p['cells']:
    if c in kn:r^=kn[c]
    else:m^=1<<c
  rows.append(m|r<<N)
piv={}
for r in rows:
  for c,q in piv.items():
    if r>>c&1:r^=q
  if r&((1<<N)-1):
    c=(r&-r).bit_length()-1
    for d in piv:
      if piv[d]>>c&1:piv[d]^=r
    piv[c]=r
print(len(piv))
for c,q in piv.items():kn[c]=q>>N
a1=''.join(str(kn[i]) for i in range(N));print(zlib.crc32(a1.encode()),hex(zlib.crc32(a1.encode())))
j=o[1][0]['json'];p=257
def run(a,b,S,xs):
  for x in xs:
    y=(a*x+b+S)%p;S=(3*S+5*x+y)%p;yield y
for a in range(1,p):
  xs,ys=j['probes'][0];c=(ys[0]-a*xs[0])%p;d=(ys[1]-a*xs[1]-5*xs[0]-ys[0])%p
  S=(d-c)*pow(2,-1,p)%p;b=(c-S)%p
  if all(list(run(a,b,S,x))==y for x,y in j['probes']):
    r=[]
    for y in j['target']:
      x=(y-b-S)*pow(a,-1,p)%p;r.append(x);S=(3*S+5*x+y)%p
    a2=bytes(r).decode();print(a,b,a2,hashlib.sha256(a2.encode()).hexdigest()==j['answer_sha256'])
save(1,[a1,a2])
