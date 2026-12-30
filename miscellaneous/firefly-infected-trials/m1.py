from lib2 import *
d=obs(1,0)[0];W=d['width'];F=(1<<W)-1
rot=lambda x,r:((x<<r)|(x>>(W-r)))&F
def f(R,b):
    l=rot(b,1);r=rot(b,W-1);o=0
    for i in range(8):
        if R>>i&1:o|=(l if i&4 else ~l)&(b if i&2 else ~b)&(r if i&1 else ~r)
    return o&F
C1=[]
for R in range(256):
    rs=None
    for c in d['calibration']:
        a,b=c['initial']
        for _ in range(c['steps']):a,b=b,a^f(R,b)
        s={r for r in range(W) if [rot(a,r),rot(b,r)]==c['exported']}
        rs=s if rs is None else rs&s
        if not rs:break
    for r in rs or ():
        a,b=[rot(x,(W-r)%W) for x in d['exported_terminal']]
        for _ in range(d['main_steps']):a,b=b^f(R,a),a
        print(R,r);C1+=[f'{R},{r},{a},{b}',f'{R},{(W-r)%W},{a},{b}']
p=obs(1,1)[0];n=p['width']**2
rows=[1<<int(k)|v<<n for k,v in p['known'].items()]+[sum(1<<c for c in q['cells'])|q['parity']<<n for q in p['parities']]
x,N=gf2(rows,n);s=''.join(str(x>>i&1) for i in range(n));print(len(N),zlib.crc32(s.encode())==p['checksum'])
multi(1,C1,[s])
