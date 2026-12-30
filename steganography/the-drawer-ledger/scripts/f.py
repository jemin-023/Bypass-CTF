import sys,itertools
from collections import defaultdict,Counter
O=sys.argv[1];b=open(O+'/inner.bin','rb').read();l=int.from_bytes(b[4:6],'big');rest=b[6+l:]
rec=[]
for i in range(256):
    q=rest[9*i:9*i+9];g=int.from_bytes(q[:2],'big');rec.append((g>>8&15,g>>4&15,g&15,*(int.from_bytes(q[k:k+2],'big') for k in(2,4,6)),q[8]))
for n in range(3):
    print('group',n);[print(' '.join('%2d'%rec[r*16+c][n] for c in range(16))) for r in range(16)]
    print('latin',all(len({rec[r*16+c][n] for c in range(16)})==16 for r in range(16)),all(len({rec[r*16+c][n] for r in range(16)})==16 for c in range(16)))
for m,n in((0,1),(0,2),(1,2)):print('orth',m,n,len({(x[m],x[n]) for x in rec}))
print('mask sizes',[Counter(x[k].bit_count() for x in rec) for k in(3,4,5)])
def gm(a,b,p):
    r=0
    while b:
        if b&1:r^=a
        a<<=1
        if a&16:a^=p
        b>>=1
    return r
for p in(0x13,0x19,0x1f):
  for lam in range(1,16):
    for k in range(3):
        A=[65535]*16;Gc=defaultdict(set)
        for i,x in enumerate(rec):
            r,c=divmod(i,16);L=r^gm(lam,c,p);A[L]&=x[3+k];Gc[L].add(x[k])
        if all(A):print('poly',hex(p),'lam',lam,'grid',k,[bin(m).count('1') for m in A])
        if all(len(s)==1 for s in Gc.values()):print('group',k,'is class',hex(p),lam)
