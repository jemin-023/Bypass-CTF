from PIL import Image;import numpy as np,collections,pickle
a=np.array(Image.open('i.png').convert('RGB')).astype(int)
PAL={(171,165,190):'P',(218,201,160):'Y',(155,188,167):'G',(189,199,220):'B',(180,202,172):'L',(158,190,200):'C',(218,175,155):'R'}
X0={'A':1020,'B':1308,'C':1596,'D':1020,'E':1308,'F':1596};Y0={'A':112,'B':112,'C':112,'D':438,'E':438,'F':438}
s=25;white=(np.abs(a-[251,248,235]).sum(2)<8)
P={}
for p in 'ABCDEF':
  g=[];mk=[]
  for r in range(11):
    row=''
    for c in range(11):
      y0,x0=int(Y0[p]+r*s),int(X0[p]+c*s);blk=a[y0+2:int(Y0[p]+(r+1)*s)-1,x0+2:int(X0[p]+(c+1)*s)-1]
      cn=collections.Counter(map(tuple,blk.reshape(-1,3)));row+=next((PAL[k] for k,_ in cn.most_common() if k in PAL),'?')
    g.append(row)
  # white boxes
  W=white[Y0[p]:Y0[p]+275,X0[p]:X0[p]+275]
  from scipy import ndimage
  lab,n=ndimage.label(W)
  for i,sl in enumerate(ndimage.find_objects(lab)):
    ys,xs=sl;cy=(ys.start+ys.stop)/2;cx=(xs.start+xs.stop)/2
    dg=(np.abs(a[Y0[p]+ys.start:Y0[p]+ys.stop,X0[p]+xs.start:X0[p]+xs.stop]-[22,35,40]).sum(2)<80)
    mk.append((int(cy//s),int(cx//s),(ys.stop-ys.start,xs.stop-xs.start),dg))
  P[p]=(g,mk);print(p);print('\n'.join(g));print([(m[0],m[1],m[2]) for m in mk])
pickle.dump(P,open('p.pkl','wb'))
