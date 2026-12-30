from lib import *;from collections import Counter
A=load(29);fs=A[0][1];cd=fs['card.json'];W=cd['width']
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in cd['calibration']]
pm=[];mk=[]
for j in range(W):
  c=Counter((i,e[j]^o[i]) for o,e in cal for i in range(W));(i,m),n=c.most_common(1)[0];pm.append(i);mk.append(m)
print(pm,mk)
lanes=[fs['lanes/%d.bin'%j] for j in range(W)];nw=len(lanes[0])
out=bytearray()
for w in range(nw):
  word=[0]*W
  for j in range(W):word[pm[j]]=lanes[j][w]^mk[j]
  out+=bytes(word)
out=bytes(out[:cd['size']]);print(hashlib.sha256(out).hexdigest()==cd['archive_sha256']);a1=out[256:304].decode()
o=A[1][1]['observations.json'];print([k for k in o]);B=o['bases']
def digits(v):
  d=[]
  for b in B:d.append(v%b);v//=b
  return d
perm=[]
for j in range(len(B)):
  perm.append(Counter(k for v,e in o['probes'] for k,dv in enumerate(digits(v)) if dv==e[j]).most_common(1)[0][0])
print(perm)
t=o['target'];d=[0]*len(B)
for j in range(len(B)):d[perm[j]]=t[j]
v=0
for k in reversed(range(len(B))):v=v*B[k]+d[k]
a2=str(v);print(a2,sha(a2)==o.get('answer_sha256'))
save(29,[a1,a2])
