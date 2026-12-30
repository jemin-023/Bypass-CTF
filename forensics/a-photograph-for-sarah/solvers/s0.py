import sys,json,numpy as np
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
assert (im[...,0]==im[...,1]).all() and (im[...,1]==im[...,2]).all()
g=im[...,0]; print('max',g.max())
cfg=json.load(open(sys.argv[2]))
N=19;P=251
bits=''
for pn in cfg['panels']:
    p=pn['panel']; R=g[:,39*p:39*p+N]; Ng=g[:,39*p+20:39*p+20+N]
    cal=pn['calibration']
    # solve X = a x + b y + c, Y = d x + e y + f mod 19 by brute force
    sol=None
    for a in range(N):
     for b in range(N):
      for c in range(N):
        if all((a*x+b*y+c)%N==X for x,y,X,Y in cal):
          for d in range(N):
           for e in range(N):
            for f in range(N):
              if all((d*x+e*y+f)%N==Y for x,y,X,Y in cal): sol=(a,b,c,d,e,f)
    a,b,c,d,e,f=sol
    # brightness: Ng[Y,X]=s*R[y,x]+o mod P
    bs=None
    for s in range(1,P):
        o=(Ng[cal[0][3],cal[0][2]]-s*R[cal[0][1],cal[0][0]])%P
        if all((Ng[Y,X]-s*R[y,x]-o)%P==0 for x,y,X,Y in cal): bs=(s,o)
    s,o=bs; si=pow(s,-1,P)
    out=''
    for x,y in pn['readout']:
        X=(a*x+b*y+c)%N; Y=(d*x+e*y+f)%N
        M=(si*(Ng[Y,X]-o))%P
        dd=M-R[y,x]
        out+= '1' if dd==1 else '0' if dd==-1 else '?'
    print(p,sol,bs,out)
    bits+=out
tok=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).hex()
print(tok)
open(sys.argv[3],'w').write(tok)
