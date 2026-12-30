import json,hashlib,itertools
from PIL import Image
J=json.load(open('/tmp/om/survey.json'));im=Image.open('/tmp/om/Overlook_Milepost.png').convert('RGB')
LP=[tuple(c) for c in J['landmark_palette']];LG=[tuple(c) for c in J['legend']];m=37
out=[]
for ch in J['charts']:
  k=ch['chart'];phys={}
  for X in range(m):
    for Y in range(m):
      c=im.getpixel((37*k+X,Y))
      if c in LP:phys.setdefault(LP.index(c),[]).append((X,Y))
  L=ch['landmark_coordinates']
  # solve affine: try all M,b
  sol=None
  for a,bb,c,d in itertools.product(range(m),repeat=4):
    if (a*d-bb*c)%m==0:continue
    x0,y0=L[0];X0,Y0=phys[0][0]
    e=(X0-a*x0-bb*y0)%m;f=(Y0-c*x0-d*y0)%m
    if all(((a*x+bb*y+e)%m,(c*x+d*y+f)%m) in phys.get(i,[]) for i,(x,y) in enumerate(L)):sol=(a,bb,c,d,e,f);break
  print(k,{i:v for i,v in phys.items()},sol)
  a,bb,c,d,e,f=sol
  for obs in ch['range_observations']:
    cands=[]
    for x in range(m):
      for y in range(m):
        if [x,y] in L:continue
        dd=[(x-u)**2+(y-v)**2 for u,v in L]
        if sum(p!=q for p,q in zip(dd,obs))==1:cands.append((x,y))
    assert len(cands)==1,(k,obs,cands)
    x,y=cands[0];P=((a*x+bb*y+e)%m,(c*x+d*y+f)%m);col=im.getpixel((37*k+P[0],P[1]))
    out.append([k,x,y,LG.index(col)])
s=json.dumps(out,separators=(',',':'));print(s);tok=hashlib.sha256(s.encode()).hexdigest();print(tok)
open('/tmp/om/token','w').write(tok)
