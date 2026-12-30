import json,numpy as np,zlib
d=json.load(open('pages/page01.txt'));rc=d['evidence'][2]['json']
cap=np.load('p1_capture.npy').astype(float)
codes=np.array(rc['chip_candidates'],float)
sync=np.array([1 if c=='1' else -1 for c in rc['sync']],float)
B,P=3,19
nbits=16+rc['payload_bytes']*2*7
nch=nbits*31
i=np.arange(nch);starts=B*i+i//P;lens=B+((i+1)%P==0)
def chips(s):
    out=np.zeros(nch)
    for k in range(B): out+=cap[np.minimum(s+starts+k,len(cap)-1)]
    ex=lens==B+1; out[ex]+=cap[np.minimum(s+starts[ex]+B,len(cap)-1)]
    return out/lens
res=[]
for s in range(0,513):
    ch=chips(s).reshape(nbits,31)
    for ci,c in enumerate(codes):
        b=ch[:16]@c
        sc=b@sync
        res.append((abs(sc),s,ci,np.sign(sc)))
res.sort(reverse=True);print(res[:10])
np.save('p1_res.npy',np.array(res[:40]))
def ham(cw):
    # positions 1..7
    s=0
    for pos in range(1,8):
        if cw[pos-1]: s^=pos
    cw=list(cw)
    if s: cw[s-1]^=1
    return (cw[2]<<3)|(cw[4]<<2)|(cw[5]<<1)|cw[6], s
def decode(s,ci,pol):
    ch=chips(s).reshape(nbits,31)
    soft=pol*(ch@codes[ci])
    bits=(soft>0).astype(int)
    print('sync ok', ''.join(map(str,bits[:16]))==rc['sync'], 'min margin',np.min(np.abs(soft)))
    pay=bits[16:]; n=len(pay)//7
    m=pay.reshape(7,n)  # column-major: all first bits, then second...
    nib=[];fix=0
    for j in range(n):
        v,sy=ham(m[:,j]);nib.append(v);fix+=sy>0
    by=bytes((nib[2*k]<<4)|nib[2*k+1] for k in range(n//2))
    msg,crc=by[:32],by[32:]
    print(s,ci,'fixed',fix,msg,crc.hex(),'%08x'%zlib.crc32(msg), crc==zlib.crc32(msg).to_bytes(4,'big'))
decode(57,7,-1);decode(285,2,1)
