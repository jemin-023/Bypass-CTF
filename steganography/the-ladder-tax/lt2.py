import numpy as np,pickle,collections
from PIL import Image
fr=pickle.load(open('/tmp/lt/fr.pkl','rb'))
f0=np.array(Image.open('/tmp/lt/fr/000.png')).astype(int)
V=collections.defaultdict(list)
for k in range(9,129):
  a=np.array(Image.open(f'/tmp/lt/fr/{k:03d}.png')).astype(int)
  d=(a-f0)[128:392,64:136,0]
  m=d.reshape(44,6,12,6).sum((1,3))
  bits=(m>0).astype(int)
  if k==9:print(m[:3])
  a6=int(''.join(map(str,bits[0,:6])),2);b6=int(''.join(map(str,bits[0,6:])),2)
  rows=[int(''.join(map(str,bits[r])),2) for r in range(1,44)]
  bins=[None]*43
  for j in range(43):bins[(a6*j+b6)%43]=rows[j]
  V[fr[k]['dn']].append(bins)
print(sorted((k,len(v)) for k,v in V.items()))
pickle.dump(dict(V),open('/tmp/lt/V.pkl','wb'))
