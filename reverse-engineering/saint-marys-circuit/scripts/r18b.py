from lib import *
import numpy as np
O=sys.argv[1];c=load(O,18,3)[1]['json'];z=np.load(O+'/w18.npz');R=z['R'];f=float(z['f']);cb=json.load(open(O+'/cb18.json'))
nz=np.nonzero(R)[0];s0,e0=nz[0],nz[-1]+1;L=e0-s0;print(s0,e0,L)
F=np.array(c['nominal_frequency_candidates']);ix={v:i for i,v in enumerate(F)};al=c['alphabet'];K=len(c['sync'])+c['payload_symbols']+7
cum=np.concatenate([np.zeros((len(F),1)),np.cumsum(R*np.exp(-2j*np.pi*np.outer(F/f/8000,np.arange(len(R)))),1)],1)
res=[]
for sgn in(1,-1):
  for dl in c['actual_duration_delta_candidates']:
    for st in range(s0-4,s0+2):
      for tot in range(L-2,L+8):
        A=(tot-(K//2)*sgn*dl)/K
        if A!=int(A):continue
        A=int(A);b=st+np.concatenate([[0],np.cumsum([A if i%2==0 else A+sgn*dl for i in range(K)])])
        if b[-1]>len(R):continue
        e=np.abs(cum[:,b[1:]]-cum[:,b[:-1]])/np.diff(b)
        sc=np.array([e[ix[cb[a][0]]]+e[ix[cb[a][1]]] for a in al]);q=sc.argmax(0);m=''.join(al[i] for i in q)
        res.append((sc.max(0).sum(),sgn*dl,A,st,m))
res.sort(reverse=True)
for r in res[:4]:print(r)
C=[]
for r in res[:40]:
    m=r[4];x=0
    if not m.startswith(c['sync']):continue
    for ch in m[70:]:x=x*32+al.index(ch)
    if x==zlib.crc32(m[6:70].encode()):C.append(m[6:70]);print('CRC OK',r[1:4],m[6:70]);break
a2=C[0]+'|'+','.join(f'{cb[a][0]}/{cb[a][1]}' for a in al);save(O,18,open(O+'/a18_1').read(),a2)
