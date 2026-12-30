from lib import *
import numpy as np
O=sys.argv[1]
D=load(O,12,1);C=D[0]['json'];T=D[1]['json']['training']
masks=[];pol=[]
for ch in range(3):
    r=[]
    for m in range(1,32):
        e=n=0
        for t in T:
            h=0
            for i,b in enumerate(t['input']):
                x=h<<1|int(b);h=x&15;e+=par(x&m)!=int(t['output'][3*i+ch]);n+=1
        r+=[(e,m,0),(n-e,m,1)]
    r.sort();print(r[:2]);masks.append(r[0][1]);pol.append(r[0][2])
enc=[int(c) for c in C['encoded']];n=len(enc)//3
out=[[par(x&m)^q for m,q in zip(masks,pol)] for x in range(32)]
f=[0]+[1e9]*15;bk=[]
for i in range(n):
    z=enc[3*i:3*i+3];g=[1e9]*16;k=[0]*16
    for h in range(16):
        for b in(0,1):
            x=h<<1|b;c=f[h]+sum(u!=v for u,v in zip(out[x],z))
            if c<g[x&15]:g[x&15]=c;k[x&15]=x
    f=g;bk.append(k)
s=0;bits=[]
for k in reversed(bk):x=k[s];bits.append(x&1);s=x>>1
bits=bits[::-1][:C['payload_bytes']*8];B=int(''.join(map(str,bits)),2).to_bytes(C['payload_bytes'],'big')
print(f[0],B,zlib.crc32(B[:-4])==int.from_bytes(B[-4:],'big'))
a1=B[:-4].decode('latin1')+'|'+','.join(map(str,masks))+'|'+''.join(map(str,pol))
d=load(O,12,3)[0]['json'];imp=d['impulses'];xb=d['initial_x_bounds'];vb=d['initial_v_bounds'];db=d['divisors'];print(db,len(imp))
X0,V0,DD=[a.ravel() for a in np.meshgrid(np.arange(xb[0],xb[1]+1),np.arange(vb[0],vb[1]+1),np.arange(db[0],db[1]+1),indexing='ij')]
x=X0.copy();v=V0.copy();H=[]
for u in imp:v=v+u-np.floor_divide(x,DD);x=x+v;H.append(x.astype(np.int32))
fb=d['final_velocity_bounds'];ok=np.where((x==d['final_position'])&(v>=fb[0])&(v<=fb[1]))[0];print(len(ok))
H=np.array(H)[:,ok];tk=np.array([r['tick'] for r in d['readings']]);se=np.array([r['sensor'] for r in d['readings']]);print(tk.min(),tk.max())
C2=[]
for k in range(-4,5):
    q=tk+k;g0=(q>=0)&(q<len(imp))
    for g in d['gain_options']:
        for z in range(len(ok)):
            b=se[g0]-g*H[q[g0],z];bb,c=Counter(b.tolist()).most_common(1)[0]
            if c>=20:
                i=ok[z];bad=sorted(int(t) for t,s_,o in zip(tk,se,g0) if not o or s_-g*H[t+k,z]!=bb);print(c,k,g,bb)
                C2+=[f'{X0[i]},{V0[i]},{DD[i]},{v[i]},{kk},{g},{bb}|'+','.join(map(str,bad)) for kk in(k,k+1,k-1)]
print(C2);tryopen(O,12,[a1],C2)
