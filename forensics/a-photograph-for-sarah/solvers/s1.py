import sys,json,zlib,itertools,numpy as np
sys.path.insert(0,'/root/w/s')
from bmp import load
D=sys.argv[1]; card=json.load(open(D+'/plate-card.json'))
F=[np.array(c) for c in card['fiducial_bgr']]
frames=[]
for k in range(4):
    E=load(D+'/plate-%d-exposed.bmp'%k).astype(int); R=load(D+'/plate-%d-reference.bmp'%k).astype(int)
    H,W,_=R.shape
    pos=[np.argwhere((R==f).all(2)) for f in F]   # (row,col)
    found=[]
    for o in pos[0]:
        for a in pos[1]:
            u=a-o
            if u[0]==0 and u[1]==0: continue
            for b in pos[2]:
                v=b-o
                if u@v!=0 or u@u!=v@v: continue
                # bounds for cells 0..15
                ok=True
                for x in (0,15):
                    for y in (0,15):
                        p=o+x*u+y*v
                        if not(0<=p[0]<H and 0<=p[1]<W): ok=False
                if not ok: continue
                X=(E^R)&1
                for c in range(3):
                    bits=''
                    for y in range(1,16):
                        for x in range(1,16):
                            p=o+x*u+y*v
                            bits+=str(X[p[0],p[1],(x+2*y+c)%3])
                    by=bytes(int(bits[i:i+8],2) for i in range(0,208,8))
                    if zlib.crc32(by[:22])==int.from_bytes(by[22:26],'big'):
                        found.append((tuple(o),tuple(u),tuple(v),c,by))
    for f in found: print(k,f[:4],f[4][:2],f[4][2:22])
    frames+= [f[4] for f in found]
target=card['combined_crc32']
for combo in itertools.permutations(frames,3):
    if [c[0] for c in combo]==[0,1,2]:
        m=b''.join(c[2:22] for c in combo)
        if zlib.crc32(m)==target: print('MSG',m)
