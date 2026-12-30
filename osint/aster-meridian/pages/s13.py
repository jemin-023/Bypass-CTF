from lib import *;import itertools,zlib;from collections import defaultdict
A=load(13);fs=A[0][1];p=257
G=defaultdict(list)
for nme,b in fs.items():
  if not nme.endswith('.bin'):continue
  G[b[:10]].append((nme[7:-4],b[10],[int.from_bytes(b[11+2*i:13+2*i],'big') for i in range(20)]))
def interp(pts):  # returns coefficients of degree<len(pts) poly
  n=len(pts);co=[0]*n
  for i,(xi,yi) in enumerate(pts):
    num=[1];den=1
    for j,(xj,_) in enumerate(pts):
      if j!=i:num=[(a-xj*b)%p for a,b in zip([0]+num,num+[0])];den=den*(xi-xj)%p
    f=yi*pow(den,-1,p)%p
    co=[(c+f*nn)%p for c,nn in zip(co,num)]
  return co
ev=lambda co,x:sum(c*pow(x,k,p) for k,c in enumerate(co))%p
data=b'';bad=[];chunks={}
for tag,sh in G.items():
  for ex in itertools.combinations(range(len(sh)),2):
    good=[s for k,s in enumerate(sh) if k not in ex]
    ok=True;cols=[]
    for c in range(20):
      co=interp([(s[1],s[2][c]) for s in good[:8]])
      if any(ev(co,s[1])!=s[2][c] for s in good[8:]):ok=False;break
      cols.append(co)
    if ok:break
  bad+=[sh[k][0] for k in ex]
  raw=bytes(cols[c][r] for r in range(8) for c in range(20))
  idx,ln=raw[0],raw[1];txt=raw[2:2+ln];crc=int.from_bytes(raw[2+ln:6+ln],'big')
  print(tag,idx,ln,txt,crc==zlib.crc32(raw[:2+ln]))
  chunks[idx]=txt.decode()
a1=''.join(chunks[i] for i in sorted(chunks))+'|'+','.join(sorted(bad));print(a1)
o=A[1][1]['observations.json'];W=o['width']
for maskop in range(2):
  for rev in(1,0):
    grid={}
    for y,px,mv in o['rows']:
      m=mv^17;row=[x^m for x in px] if maskop==0 else px[:]
      if rev and y%2==1:row=row[::-1]
      grid[y]=row
    flat=[v for y in sorted(grid) for v in grid[y]]
    a2=''.join(o['alphabet'][flat[i]] for i in o['indices']);print(maskop,rev,a2,sha(a2)==o['answer_sha256'])
    if sha(a2)==o['answer_sha256']:save(13,[a1,a2])
