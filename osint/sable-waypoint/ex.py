from PIL import Image;import numpy as np,collections,pickle
a=np.array(Image.open('i.png').convert('RGB')).astype(int)
PAL={(171,165,190):'P',(218,201,160):'Y',(155,188,167):'G',(189,199,220):'B',(180,202,172):'L',(158,190,200):'C',(218,175,155):'R'}
dark=(np.abs(a-[22,35,40]).sum(2)<60)
def cc(block):
  c=collections.Counter(map(tuple,block.reshape(-1,3)));
  for k,_ in c.most_common():
    if k in PAL:return PAL[k]
G=[[None]*96 for _ in range(96)];GL={}
for r in range(96):
  for c in range(96):
    y,x=90+10*r,35+10*c;G[r][c]=cc(a[y:y+10,x:x+10])
    GL[(r,c)]=dark[y:y+10,x:x+10].astype(np.uint8).tobytes()
cl=collections.Counter(GL.values());print(len(cl))
pickle.dump((G,GL),open('g.pkl','wb'))
for k,n in cl.most_common(50):
  m=np.frombuffer(k,np.uint8).reshape(10,10);print(n);print('\n'.join(''.join('#' if v else '.' for v in row) for row in m))
