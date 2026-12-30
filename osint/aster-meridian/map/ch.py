import math
from collections import Counter
d=open('/mnt/user-data/uploads/31aaaf01-image.png','rb').read();p=8;k=0
while p<len(d):
  n=int.from_bytes(d[p:p+4],'big');t=d[p+4:p+8];b=d[p+8:p+8+n];p+=12+n
  if t==b'tEXt':print(t,b)
  if t==b'aSTr':
    c=Counter(b);H=-sum(v/n*math.log2(v/n) for v in c.values())
    print(k,n,'%.2f'%H,b[:40].hex(),b[-8:].hex());open(f'c{k:02d}.bin','wb').write(b);k+=1
print(len(d)-p)
